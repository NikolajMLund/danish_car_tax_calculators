"""
Validering af, at de strict beregninger fejler ved manglende egenskaber.

Kør fra danish_car_tax_calculators/:  python -m pytest tests/test_strict.py -v

Registreringsafgift (udregn_registreringsafgift_strict):
  - For hvert regime og drivmiddel giver bortfald (eller NaN) af hvert påkrævet
    input en fejl.
  - Med alle input angivet slår regimerne aldrig op i TRAIT_DEFAULTS. Det
    tjekkes ved at erstatte TRAIT_DEFAULTS med en tabel, der fejler ved opslag.
Periodisk afgift (udregn_periodisk_afgift):
  - Manglende kml (km/l-regimerne) hhv. co2 (CO2-regimet) giver en fejl.
"""
import math

import pytest

from calculators.periodiske_afgifter.periodiske_afgifter import udregn_periodisk_afgift
from calculators.registreringsafgift import regime_2007_2017, regime_2017_2020, regime_2021
from calculators.registreringsafgift.registreringsafgift import (
    paakraevede_input, udregn_registreringsafgift_strict)

# Én dato pr. regime, inkl. 2015 hvor el var afgiftsfritaget og 2017 med batterifradrag.
REG_DATOER = ["2012-06-01", "2015-06-01", "2017-06-01", "2019-06-01", "2025-06-01"]
DRIVMIDLER = ["benzin", "diesel", "el", "phev"]

FULDE_INPUT = {
    "benzin": dict(kml=19.0, co2=120.0, battery_kwh=None),
    "diesel": dict(kml=21.0, co2=125.0, battery_kwh=None),
    "el":     dict(kml=60.0, co2=0.0, battery_kwh=60.0),
    "phev":   dict(kml=40.0, co2=30.0, battery_kwh=12.0),
}
SIKKERHED = dict(airbags=6, abs_brakes=True, esp=True, ncap_5_stars=True, selealarmer=3)


def _bil(fuel):
    inputs = {k: v for k, v in {**FULDE_INPUT[fuel], **SIKKERHED}.items() if v is not None}
    return dict(pretax_price=300_000, fuel_type=fuel, **inputs)


KOMBINATIONER = [(dato, fuel) for dato in REG_DATOER for fuel in DRIVMIDLER]
MANGLER = [
    pytest.param(dato, fuel, navn, id=f"{dato}-{fuel}-uden-{navn}")
    for dato, fuel in KOMBINATIONER
    for navn in paakraevede_input(dato, fuel)
]


@pytest.mark.parametrize("dato, fuel, navn", MANGLER)
def test_manglende_input_fejler(dato, fuel, navn):
    bil = _bil(fuel)
    del bil[navn]
    with pytest.raises(ValueError, match=f"'{navn}' skal angives"):
        udregn_registreringsafgift_strict(registration_date=dato, **bil)


@pytest.mark.parametrize("dato, fuel, navn", MANGLER)
def test_nan_input_fejler(dato, fuel, navn):
    bil = _bil(fuel)
    bil[navn] = float("nan")
    with pytest.raises((ValueError, TypeError)):
        udregn_registreringsafgift_strict(registration_date=dato, **bil)


class _IngenDefaults(dict):
    """Erstatning for TRAIT_DEFAULTS, der fejler ved opslag af andet end `tilladte`."""

    def __init__(self, original, tilladte=()):
        super().__init__(original)
        self.tilladte = set(tilladte)

    def __getitem__(self, key):
        if key not in self.tilladte:
            raise AssertionError(f"TRAIT_DEFAULTS[{key!r}] blev slået op i strict-beregningen")
        return super().__getitem__(key)

    def get(self, key, default=None):
        return self[key] if key in self else default


@pytest.mark.parametrize("dato, fuel", KOMBINATIONER)
def test_ingen_trait_defaults_bruges(monkeypatch, dato, fuel):
    for regime in (regime_2007_2017, regime_2021):
        monkeypatch.setattr(regime, "TRAIT_DEFAULTS", _IngenDefaults(regime.TRAIT_DEFAULTS))
    # regime_2017_2020 slår abs_brakes/esp op, men bruger dem ikke (ingen ABS/ESP-fradrag).
    monkeypatch.setattr(regime_2017_2020, "TRAIT_DEFAULTS",
                        _IngenDefaults(regime_2017_2020.TRAIT_DEFAULTS, ("abs_brakes", "esp")))

    afgift = udregn_registreringsafgift_strict(registration_date=dato, **_bil(fuel))
    assert math.isfinite(afgift) and afgift >= 0


@pytest.mark.parametrize("dato, fuel", KOMBINATIONER)
def test_ubrugte_abs_esp_paavirker_ikke_2017_2020(dato, fuel):
    if paakraevede_input(dato, fuel) != paakraevede_input("2019-06-01", fuel):
        pytest.skip("kun regime_2017_2020")
    med = udregn_registreringsafgift_strict(registration_date=dato, **_bil(fuel))
    uden = udregn_registreringsafgift_strict(
        registration_date=dato, **{**_bil(fuel), "abs_brakes": False, "esp": False})
    assert med == uden


# --- Periodisk afgift ------------------------------------------------------
PERIODISK = [
    pytest.param("2015-06-01", "kml", id="kml-regime-foer-uden-kml"),
    pytest.param("2019-06-01", "kml", id="kml-regime-efter-uden-kml"),
    pytest.param("2025-06-01", "co2", id="co2-regime-uden-co2"),
]


@pytest.mark.parametrize("fuel", DRIVMIDLER)
@pytest.mark.parametrize("dato, navn", PERIODISK)
def test_periodisk_manglende_input_fejler(dato, navn, fuel):
    inputs = {k: v for k, v in FULDE_INPUT[fuel].items() if k in ("kml", "co2") and k != navn}
    with pytest.raises(ValueError, match=f"{navn}.*skal angives"):
        udregn_periodisk_afgift(fuel, dato, t=dato, f=dato, **inputs)


PERIODISK_INPUT = {"2015-06-01": dict(kml=21.0), "2019-06-01": dict(kml=21.0),
                   "2025-06-01": dict(co2=125.0)}


@pytest.mark.parametrize("fuel", ["Diesel ", " diesel", "dísel", "elbil", "", "gas", None, 1])
@pytest.mark.parametrize("dato", PERIODISK_INPUT)
def test_periodisk_ukendt_fuel_type_fejler(dato, fuel):
    with pytest.raises((ValueError, TypeError), match="fuel_type"):
        udregn_periodisk_afgift(fuel, dato, t=dato, f=dato, **PERIODISK_INPUT[dato])


@pytest.mark.parametrize("dato", PERIODISK_INPUT)
def test_periodisk_store_bogstaver_som_smaa(dato):
    kw = dict(registration_date=dato, t=dato, f=dato, **PERIODISK_INPUT[dato])
    assert udregn_periodisk_afgift("Diesel", **kw) == udregn_periodisk_afgift("diesel", **kw)


@pytest.mark.parametrize("dato", ["2015-06-01", "2019-06-01"])
def test_periodisk_brint_tilladt_i_kml_regimer(dato):
    assert udregn_periodisk_afgift("brint", dato, t=dato, f=dato, kml=30.0) >= 0


@pytest.mark.parametrize("vaerdi", [-1.0, float("inf"), "21", True])
@pytest.mark.parametrize("dato", PERIODISK_INPUT)
def test_periodisk_ugyldig_maal_fejler(dato, vaerdi):
    navn = next(iter(PERIODISK_INPUT[dato]))
    with pytest.raises((ValueError, TypeError), match=navn):
        udregn_periodisk_afgift("benzin", dato, t=dato, f=dato, **{navn: vaerdi})


@pytest.mark.parametrize("fuel", DRIVMIDLER)
@pytest.mark.parametrize("dato, navn", PERIODISK)
def test_periodisk_nan_fejler(dato, navn, fuel):
    inputs = {k: v for k, v in FULDE_INPUT[fuel].items() if k in ("kml", "co2")}
    inputs[navn] = float("nan")
    with pytest.raises(ValueError):
        udregn_periodisk_afgift(fuel, dato, t=dato, f=dato, **inputs)
