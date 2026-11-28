"""
Fælles indgang til de periodiske afgifter på tværs af de tre regimer.

Hvilket regime en bil hører under afgøres af dens REGISTRERINGSDATO, mens
selve afgiften slås op langs de to tidsmargener t og f (se tools.py):

    kmprliter_regime_foer    1997-07-01 -> 2017-10-03   opslag via km/l
    kmprliter_regime_efter   2017-10-03 -> 2021-07-01   opslag via km/l
    co2_regime               2021-07-01 -> åben         opslag via g CO2/km

Perioderne er sammenhængende og har samme (start, slut)-form som alle andre
vinduer i pakken — start inklusiv, slut eksklusiv. Derfor kan regimevalget
laves med det samme opslag som resten: tools.active.
"""

from datetime import date

from . import kmprliter_regime_foer as foer
from . import kmprliter_regime_efter as efter
from . import co2_regime as co2_reg
from .tools import active

# Registret har samme form som en satstabel: [(start, slut), payload], hvor
# payload'en her er selve regimemodulet.
REGIMER = [
    [foer.registration_periode, foer],
    [efter.registration_periode, efter],
    [co2_reg.registration_periode, co2_reg],
]


def vaelg_regime(registration_date):
    """Regimemodulet der gælder for en bil registreret på den givne dato.
    Kaster ValueError for datoer før 1997-07-01, som ingen af regimerne dækker."""
    return active(REGIMER, date.fromisoformat(registration_date))


def udregn_periodisk_afgift(fuel_type, registration_date, t, f,
                           kml=None, co2=None, koretoj="person", per_year=1):
    """Halvårlig brændstofforbrugsafgift for et køretøj, uanset regime.

    fuel_type:         'benzin', 'diesel', 'el', 'phev' eller 'brint'. Andre
                       værdier, også med mellemrum, giver ValueError.
    registration_date: bilens registreringsdato — afgør hvilket regime der gælder.
    t:                 datostreng — hvilken lovgivning der var gældende.
    f:                 datostreng — hvilket kalenderår afgiften beregnes for,
                       som loven var tiltænkt på tidspunkt t.
    kml:               brændstofforbrug i km/liter. Kræves for biler registreret
                       før 2021-07-01.
    co2:               WLTP CO2-udslip i g/km. Kræves for biler registreret
                       2021-07-01 eller senere.
    koretoj:           'person' (default) eller 'vare'. Bruges kun af
                       kmprliter_efter-kohorten; de øvrige regimer skelner ikke.
    per_year:          1 = halvårlig afgift (default), 2 = årlig afgift.

    Returnerer samlet afgift i kr.
    """
    regime = vaelg_regime(registration_date)

    if regime is co2_reg:
        if co2 is None:
            raise ValueError(
                f"co2 (g/km) skal angives for biler registreret {registration_date} "
                f"— CO2-regimet gælder fra {co2_reg.registration_periode[0]}")
        return regime.co2_periodisk_afgift(fuel_type, co2, t, f, per_year=per_year)

    if kml is None:
        raise ValueError(
            f"kml skal angives for biler registreret {registration_date} "
            f"— km/l-regimet gælder indtil {co2_reg.registration_periode[0]}")

    # Kun efter-kohorten har egne tabeller for person- og varebiler.
    if regime is efter:
        return regime.kml_periodisk_afgift(fuel_type, kml, t, f,
                                           koretoj=koretoj, per_year=per_year)
    if regime is foer: 
        return regime.kml_periodisk_afgift(fuel_type, kml, t, f,
                                          per_year=per_year)


if __name__ == "__main__":
    for reg in ("1999-05-01", "2017-10-02", "2017-10-03", "2021-06-30", "2021-07-01"):
        print(f"  {reg} -> {vaelg_regime(reg).__name__}")

    print()
    t = f = "2024-07-01"
    print("  diesel 15 km/l, reg. 2015-01-01:",
          udregn_periodisk_afgift("diesel", "2015-01-01", t, f, kml=15))
    print("  diesel 15 km/l, reg. 2019-01-01:",
          udregn_periodisk_afgift("diesel", "2019-01-01", t, f, kml=15))
    print("  diesel 120 g/km, reg. 2022-01-01:",
          udregn_periodisk_afgift("diesel", "2022-01-01", t, f, co2=120))
