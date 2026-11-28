"""
Validering af registreringsafgift-modulet, regime_2021 (biler reg. fra 18/12 2020).

Kør fra danish_car_tax_calculators/:  python -m pytest tests -v

V1: §20-/§4-regulerede satser (regime_2021.reguler_satser) mod offentliggjorte
    nominelle værdier (skm.dk-årssiderne og registreringsafgiftslovens § 4, stk. 4).
V2: Gennemregnede eksempler fra LeasePlan-faktaarket 2021 (regime_2021.beregn_afgift).
Smoke: afgiften kan beregnes for alle år 2021-2026 og alle drivmidler og er
    ikke-negativ og voksende i pris.
Tjeklisten over antagelser (TO_VERIFY) til manuel kontrol printes til sidst i
pytest-outputtet, se conftest.py.
"""
import datetime

import pytest

from calculators.registreringsafgift import regime_2021

AAR = range(2021, 2027)


# --- V1: regulerede satser mod offentliggjorte værdier --------------------
# Kilder: skm.dk "Beløbsgrænser i skattelovgivningen der reguleres efter
# personskattelovens § 20", årssiderne 2021-2026, samt de offentliggjorte
# CO2-satser og CO2-grænser (registreringsafgiftslovens § 4).
KNAEK_LAV = {2021: 65_000, 2022: 65_800, 2023: 67_800,
             2024: 70_200, 2025: 72_900, 2026: 76_400}
KNAEK_HOEJ = {2021: 202_200, 2022: 204_600, 2023: 210_600,
              2024: 218_100, 2025: 226_500, 2026: 237_400}
BUNDFRADRAG = {2021: 21_700, 2022: 21_900, 2023: 22_600,
               2024: 23_400, 2025: 24_300, 2026: 25_500}
CO2_BELOB = {2021: (250, 500, 950), 2022: (253, 506, 961), 2023: (261, 521, 990),
             2024: (270, 539, 1_024), 2025: (280, 560, 1_064), 2026: (294, 587, 1_115)}
# 2023/2024: Den juridiske vejledning I.A.1.4.2 (2023-2 og 2024-2), https://tax.dk/jv-2023-2/ia/I_A_1_4_2.htm
CO2_GRAENSER = {2021: (125, 160), 2023: (117, 150), 2024: (113, 145),
                2025: (109, 139), 2026: (107, 137)}

SATSER = {
    "lavt skalaknæk":    (KNAEK_LAV,    lambda s: s["basissatser"][0][0]),
    "højt skalaknæk":    (KNAEK_HOEJ,   lambda s: s["basissatser"][1][0]),
    "bundfradrag":       (BUNDFRADRAG,  lambda s: s["basisfradrag"]),
    "CO2-sats (kr/g)":   (CO2_BELOB,    lambda s: tuple(belob for _, belob in s["co2satser"])),
    "CO2-grænse (g/km)": (CO2_GRAENSER, lambda s: (s["co2satser"][0][0], s["co2satser"][1][0])),
}

def _ascii_id(tekst):
    """pytest escaper æ/ø/å i test-id'er (fx 'h\\xf8jt'), så de staves ud i stedet."""
    for dk, ascii_ in (("æ", "ae"), ("ø", "oe"), ("å", "aa")):
        tekst = tekst.replace(dk, ascii_)
    return tekst


V1_CASES = [
    pytest.param(year, navn, id=_ascii_id(f"{year}-{navn}"))
    for navn, (offentliggjort, _) in SATSER.items()
    for year in AAR
    if year in offentliggjort
]


@pytest.mark.parametrize("year, navn", V1_CASES)
def test_v1_regulerede_satser(year, navn):
    offentliggjort, hent = SATSER[navn]
    beregnet = hent(regime_2021.reguler_satser(year, psl20_year=year))
    assert beregnet == offentliggjort[year], (
        f"{year} {navn}: beregnet {beregnet}, offentliggjort {offentliggjort[year]}")


# --- V2: offentliggjorte regneeksempler (LeasePlan 2021) ------------------
# Kilde: 'De nye bilafgifter kort fortalt' (LeasePlan, 2021), side 8:
# https://www.leaseplan.com/-/media/leaseplan-digital/dk/public-pages/pdf/lpdk-de-nye-bilafgifter-kort-fortalt_v3.pdf
D_2021 = datetime.date(2021, 7, 1)


@pytest.mark.parametrize("kwargs, forventet, tol", [
    pytest.param(dict(afgiftspligtigvaerdi=376_202, reg_date=D_2021, fuel_type="benzin", co2=175),
                 435_173, 1.0, id="Benzinbil 376.202 kr, 175 g CO2-km"),
    pytest.param(dict(afgiftspligtigvaerdi=349_054, reg_date=D_2021, fuel_type="phev", co2=33,
                      battery_kwh=9.9),
                 91_505, 2.0, id="PHEV 349.054 kr, 33 g CO2-km, 9,9 kWh"),
    pytest.param(dict(afgiftspligtigvaerdi=444_900, reg_date=D_2021, fuel_type="el", co2=0,
                      battery_kwh=85.84),
                 0, 0.5, id="Elbil 444.900 kr, 85,84 kWh"),
])
def test_v2_eksempler(kwargs, forventet, tol):
    beregnet = regime_2021.beregn_afgift(**kwargs)
    besked = (f"beregnet {beregnet:,.1f} kr, forventet {forventet:,.0f} kr, "
              f"afvigelse {beregnet - forventet:+,.1f} kr (tolerance {tol} kr)")
    print(besked)
    assert beregnet == pytest.approx(forventet, abs=tol), besked


# --- Smoke: alle år og drivmidler -----------------------------------------
DRIVMIDLER = {
    "benzin": dict(co2=120.0),
    "diesel": dict(co2=110.0),
    "el":     dict(co2=0.0, battery_kwh=60.0),
    "phev":   dict(co2=30.0, battery_kwh=12.0),
}


@pytest.mark.parametrize("fuel", DRIVMIDLER)
@pytest.mark.parametrize("year", AAR)
def test_smoke_ikke_negativ_og_voksende_i_pris(year, fuel):
    d = datetime.date(year, 7, 1)
    a1 = regime_2021.beregn_afgift(200_000, d, fuel, **DRIVMIDLER[fuel])
    a2 = regime_2021.beregn_afgift(400_000, d, fuel, **DRIVMIDLER[fuel])
    assert a1 >= 0, f"negativ afgift ved 200.000 kr: {a1:,.0f} kr"
    assert a2 >= a1, f"afgiften falder med prisen: 200.000 kr -> {a1:,.0f} kr, 400.000 kr -> {a2:,.0f} kr"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
