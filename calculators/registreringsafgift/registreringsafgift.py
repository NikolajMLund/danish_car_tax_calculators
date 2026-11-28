"""
Registreringsafgift for personbiler, 2010-2026.

Regimerne (én fil pr. hovedreform i data/registreringsafgift/):
  regime_2007_2017:  1/1 2010 - 2/10 2017   105 % / 180 % (150 % fra FL16), km/l-fradrag,
                                            sikkerhedsfradrag, el fritaget t.o.m. 2015
  regime_2017_2020:  3/10 2017 - 17/12 2020 85 % / 150 %, km/l-grænser 20/22,
                                            batterifradrag, el/phev indfasning 20 pct.
  regime_2021:       fra 18/12 2020         25 % / 85 % / 150 % + CO2-tillæg,
                                            el/phev indfasning + bundfradrag

Beløbsgrænser opreguleres fra grundbeløb (2010-niveau) efter personskattelovens § 20
(data/registreringsafgift/psl20.py); øvrige beløb er faste nominelle satser pr. år.

Begrænsning: kun personbiler (ikke varebiler, motorcykler, taxa m.v.).

Kilder: se de enkelte regime-filer. Valider beregningerne med
validate_registreringsafgift.py, som også printer en tjekliste over antagelser
(TO_VERIFY) til manuel kontrol.
"""
import math
from datetime import date

import numpy as np

from . import regime_2007_2017, regime_2017_2020, regime_2021

_CUT_2017 = date(2017, 10, 3)   # L 1195/2017, virkning fra fremsættelsen 3/10 2017
_CUT_2021 = date(2020, 12, 18)  # Lov nr. 203/2021, tilbagevirkende kraft fra 18/12 2020
_MIN_DATO = date(2010, 1, 1)


def _regime(reg: date):
    if reg < _MIN_DATO:
        raise ValueError(f"Registreringsafgift før {_MIN_DATO.isoformat()} er ikke implementeret.")
    if reg >= _CUT_2021:
        return regime_2021
    if reg >= _CUT_2017:
        return regime_2017_2020
    return regime_2007_2017


def _anvend_trait_defaults(regime, fuel_type, kml, traits):
    """Udfylder manglende traits/kml med det valgte regimes TRAIT_DEFAULTS.

    Defaults defineres i det enkelte regime-modul og anvendes centralt her, så
    regimernes beregn_afgift kan antage, at værdierne er sat. battery_kwh er
    indekseret efter drivmiddel; kml_el er el-bilens benzinækvivalente km/l.
    Kun værdier, der ikke allerede er angivet (None), udfyldes.
    """
    defaults = getattr(regime, "TRAIT_DEFAULTS", {})

    if traits.get("battery_kwh") is None and "battery_kwh" in defaults:
        bk = defaults["battery_kwh"].get(fuel_type)
        if bk is not None:
            traits["battery_kwh"] = bk

    if kml is None and fuel_type == "el" and "kml_el" in defaults:
        kml = defaults["kml_el"]

    for key, value in defaults.items():
        if key in ("battery_kwh", "kml_el"):
            continue
        if traits.get(key) is None:
            traits[key] = value

    return kml, traits


def udregn_registreringsafgift(
    pretax_price: float,
    registration_date: str,
    fuel_type: str,
    co2: float = None,
    kml: float = None,
    psl20_year: int = None,
    **traits,
) -> float:
    """
    Beregner registreringsafgiften for en personbil.

    pretax_price:      pris inkl. moms, før registreringsafgift (kr)
    registration_date: registreringsdato som streng, fx '2019-06-15'
    fuel_type:         'benzin', 'diesel', 'el' eller 'phev'
    co2:               WLTP CO2-udslip i g/km (kræves for biler reg. fra 18/12 2020)
    kml:               brændstoføkonomi i km/l (kræves for benzin/diesel/phev reg. før 18/12 2020)
    **traits:          bilspecifikke egenskaber med era-typiske defaults, fx battery_kwh,
                       airbags, abs_brakes, esp, ncap_5_stars, selealarmer
                       (se TRAIT_DEFAULTS i regime-filerne)

    Returnerer afgiften i kr.
    """
    reg = date.fromisoformat(registration_date)
    regime = _regime(reg)
    fuel_type = fuel_type.lower()
    kml, traits = _anvend_trait_defaults(regime, fuel_type, kml, traits)
    return regime.beregn_afgift(
        pretax_price, reg, fuel_type, psl20_year=psl20_year, co2=co2, kml=kml, **traits
    )


_FUEL_TYPES = ("benzin", "diesel", "el", "phev")
_BOOL_TRAITS = ("abs_brakes", "esp", "ncap_5_stars")


def paakraevede_input(registration_date: str, fuel_type: str) -> tuple:
    """De input, regimet faktisk bruger for en bil med den givne registreringsdato
    og det givne drivmiddel. Det er præcis disse, udregn_registreringsafgift_strict kræver."""
    regime = _regime(date.fromisoformat(registration_date))
    fuel_type = fuel_type.lower()
    if fuel_type not in _FUEL_TYPES:
        raise ValueError(f"Ukendt fuel_type '{fuel_type}'. Brug en af {_FUEL_TYPES}.")

    if regime is regime_2021:
        krav = ["co2"]
    elif regime is regime_2017_2020:
        # abs_brakes/esp gav ikke længere fradrag efter 3/10 2017.
        krav = ["kml", "airbags", "ncap_5_stars", "selealarmer"]
    else:
        krav = ["kml", "airbags", "abs_brakes", "esp", "ncap_5_stars", "selealarmer"]

    # PHEV afgiftsberigtiges konventionelt i 2007-2017-regimet (intet batterifradrag).
    if fuel_type == "el" or (fuel_type == "phev" and regime is not regime_2007_2017):
        krav.append("battery_kwh")
    return tuple(krav)


def _valider_input(navn, value):
    if value is None:
        raise ValueError(f"'{navn}' skal angives (ingen TRAIT_DEFAULTS i strict-beregningen).")
    if navn in _BOOL_TRAITS:
        if not isinstance(value, (bool, np.bool_)):
            raise TypeError(f"'{navn}' skal være bool, fik {value!r} ({type(value).__name__}).")
        return
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.number)):
        raise TypeError(f"'{navn}' skal være et tal, fik {value!r} ({type(value).__name__}).")
    if not math.isfinite(value):
        raise ValueError(f"'{navn}' skal være et endeligt tal, fik {value!r}.")
    if value < 0:
        raise ValueError(f"'{navn}' kan ikke være negativ, fik {value!r}.")


def udregn_registreringsafgift_strict(
    pretax_price: float,
    registration_date: str,
    fuel_type: str,
    psl20_year: int = None,
    **inputs,
) -> float:
    """
    Som udregn_registreringsafgift, men uden TRAIT_DEFAULTS og med validering.

    Alle input, regimet bruger (se paakraevede_input), skal angives eksplicit som
    endelige, ikke-negative tal (bool for abs_brakes, esp, ncap_5_stars). Input,
    som regimet ikke bruger, ignoreres, så en bil kan beskrives med både kml og co2
    på tværs af regimer. Ukendte navne (fx stavefejl) giver TypeError, og et
    resultat, der ikke er et endeligt, ikke-negativt tal, giver ArithmeticError.
    """
    tilladte = {"co2", "kml", "battery_kwh", "airbags", "selealarmer", *_BOOL_TRAITS}
    ukendte = set(inputs) - tilladte
    if ukendte:
        raise TypeError(f"Ukendte input: {sorted(ukendte)}. Tilladte: {sorted(tilladte)}.")

    reg = date.fromisoformat(registration_date)
    regime = _regime(reg)
    fuel_type = fuel_type.lower()
    krav = paakraevede_input(registration_date, fuel_type)

    _valider_input("pretax_price", pretax_price)
    for navn in krav:
        _valider_input(navn, inputs.get(navn))

    if regime is regime_2021 and fuel_type == "el" and inputs["co2"] != 0:
        raise ValueError(f"En elbil skal have co2 = 0 g/km, fik {inputs['co2']!r}.")

    afgift = regime.beregn_afgift(
        pretax_price, reg, fuel_type, psl20_year=psl20_year,
        **{navn: inputs[navn] for navn in krav},
    )
    if not (math.isfinite(afgift) and afgift >= 0):
        raise ArithmeticError(f"Ugyldig registreringsafgift {afgift!r} for {fuel_type}, reg. {registration_date}.")
    return float(afgift)


def nypris(
    pretax_price: float,
    registration_date: str,
    fuel_type: str,
    co2: float = None,
    kml: float = None,
    psl20_year: None | int  = None,  
    **traits,
) -> float:
    """
    Pris efter registreringsafgift: pretax_price + udregn_registreringsafgift(...).
    psl20_year: If None: adjusts according to registration date. if int/year adjust according to year.

    """
    return pretax_price + udregn_registreringsafgift(
        pretax_price, registration_date, fuel_type, psl20_year=psl20_year, co2=co2, kml=kml, **traits
    )


def plot_registreringsafgift(
    dates=("2012-07-01", "2019-07-01", "2024-07-01", "2025-07-01"),
    co2_benzin: float = 120.0,
    kml_benzin: float = 18.0,
    max_price: int = 800_000,
    show_posttax: bool = False,
):
    """
    Plotter registreringsafgift (eller pris efter afgift) som funktion af pris før afgift,
    ét delplot pr. registreringsdato.

    co2_benzin/kml_benzin: egenskaber for benzinbil-kurven (CO2 bruges fra 18/12 2020,
    km/l før). PHEV: 30 g CO2/km hhv. 33 km/l; el: 0 g CO2/km.
    """
    import numpy as np
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    prices = np.linspace(0, max_price, 2000)
    vehicle_types = [
        ("benzin", f"Benzin ({co2_benzin:g} g CO2/km / {kml_benzin:g} km/l)",
         {"co2": co2_benzin, "kml": kml_benzin}),
        ("phev", "PHEV-hybrid", {"co2": 30.0, "kml": 33.0}),
        ("el", "Elbil", {"co2": 0.0}),
    ]
    type_dash = {"benzin": "solid", "phev": "dash", "el": "dot"}
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]

    fig = make_subplots(rows=1, cols=len(dates), subplot_titles=list(dates), shared_yaxes=True)

    for col, d in enumerate(dates, start=1):
        color = colors[(col - 1) % len(colors)]
        for vtype, label, kwargs in vehicle_types:
            afgift = [udregn_registreringsafgift(
                    pretax_price=p, 
                    registration_date=d, 
                    fuel_type=vtype, 
                    **kwargs)
                for p in prices]
            y_vals = afgift if not show_posttax else [p + a for p, a in zip(prices, afgift)]
            fig.add_trace(go.Scatter(
                x=prices / 1000,
                y=[v / 1000 for v in y_vals],
                mode="lines",
                name=label,
                line=dict(color=color, dash=type_dash[vtype]),
                showlegend=(col == 1),
            ), row=1, col=col)

        if show_posttax:
            fig.add_trace(go.Scatter(
                x=prices / 1000, y=prices / 1000, mode="lines",
                name="Ingen afgift (reference)",
                line=dict(color="black", dash="dot", width=1),
                showlegend=(col == 1),
            ), row=1, col=col)

    y_label = "Pris efter afgift (1.000 kr)" if show_posttax else "Registreringsafgift (1.000 kr)"
    fig.update_xaxes(title_text="Pris før afgift (1.000 kr)")
    fig.update_yaxes(title_text=y_label, col=1)
    fig.update_layout(
        title="Registreringsafgift efter køretøjstype og registreringsdato",
        width=400 * len(dates) + 200,
        height=600,
        legend=dict(title="Køretøjstype"),
    )
    fig.show()
    return fig


if __name__ == "__main__":
    plot_registreringsafgift()
    plot_registreringsafgift(show_posttax=True)
