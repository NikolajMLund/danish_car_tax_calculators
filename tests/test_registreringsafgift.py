"""
Validering af registreringsafgift-modulet, regime_2021 (biler reg. fra 18/12 2020).

Kør fra denne mappe:  python validate_registreringsafgift.py

V1: §20-/§4-regulerede satser (regime_2021.reguler_satser) mod offentliggjorte
    nominelle værdier (skm.dk-årssiderne og registreringsafgiftslovens § 4, stk. 4).
V2: Gennemregnede eksempler fra LeasePlan-faktaarket 2021 (regime_2021.beregn_afgift).
Smoke: afgiften kan beregnes for alle år 2021-2026 og alle drivmidler og er
    ikke-negativ og voksende i pris.
V4: Tjekliste over antagelser (TO_VERIFY) til manuel kontrol.

Bemærk: testene kalder regime_2021.beregn_afgift direkte. Den fælles indgang
udregn_registreringsafgift i registreringsafgift.py kalder fortsat .beregn (det
gamle navn) og rammer derfor ikke regime_2021 endnu - se note nederst.
"""
import datetime
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from calculators.registreringsafgift import regime_2007_2017, regime_2017_2020, regime_2021


def test_v1_regulerede_satser():
    """Offentliggjorte nominelle satser mod regime_2021.reguler_satser."""
    # Kilder: skm.dk "Beløbsgrænser i skattelovgivningen der reguleres efter
    # personskattelovens § 20", årssiderne 2021-2026, samt de offentliggjorte
    # CO2-satser og CO2-grænser (registreringsafgiftslovens § 4).
    knaek_lav = {2021: 65_000, 2022: 65_800, 2023: 67_800,
                 2024: 70_200, 2025: 72_900, 2026: 76_400}
    knaek_hoej = {2021: 202_200, 2022: 204_600, 2023: 210_600,
                  2024: 218_100, 2025: 226_500, 2026: 237_400}
    bundfradrag = {2021: 21_700, 2022: 21_900, 2023: 22_600,
                   2024: 23_400, 2025: 24_300, 2026: 25_500}
    co2_belob = {2021: (250, 500, 950), 2022: (253, 506, 961), 2023: (261, 521, 990),
                 2024: (270, 539, 1_024), 2025: (280, 560, 1_064), 2026: (294, 587, 1_115)}
    co2_graenser = {2021: (125, 160), 2025: (109, 139), 2026: (107, 137)}

    fails = []
    for year in range(2021, 2027):
        s = regime_2021.reguler_satser(year, None)
        checks = [
            ("lavt skalaknæk ", s["basissatser"][0][0], knaek_lav[year]),
            ("højt skalaknæk ", s["basissatser"][1][0], knaek_hoej[year]),
            ("bundfradrag    ", s["basisfradrag"], bundfradrag[year]),
            ("CO2-sats (kr/g)", tuple(belob for _, belob in s["co2satser"]), co2_belob[year]),
        ]
        if year in co2_graenser:
            graenser = (s["co2satser"][0][0], s["co2satser"][1][0])
            checks.append(("CO2-grænse (g/km)", graenser, co2_graenser[year]))
        for navn, got, expected in checks:
            ok = got == expected
            if not ok:
                fails.append((year, navn.strip(), expected, got))
            print(f"  {'OK  ' if ok else 'FAIL'} {year} {navn}: beregnet {got}, offentliggjort {expected}")

    assert not fails, f"V1: {len(fails)} afvigelse(r): {fails}"
    print("V1 bestået: alle regulerede satser rammer de offentliggjorte værdier.\n")


def test_v2_eksempler():
    """Gennemregnede eksempler fra LeasePlan-faktaarket (registrering i 2021).

    Kilde: 'De nye bilafgifter kort fortalt' (LeasePlan, 2021), side 8:
    https://www.leaseplan.com/-/media/leaseplan-digital/dk/public-pages/pdf/lpdk-de-nye-bilafgifter-kort-fortalt_v3.pdf
    """
    d = datetime.date(2021, 7, 1)
    cases = [
        # (beskrivelse, kwargs, forventet afgift, tolerance)
        ("Benzinbil 376.202 kr, 175 g CO2/km",
         dict(afgiftspligtigvaerdi=376_202, reg_date=d, fuel_type="benzin", co2=175),
         435_173, 1.0),
        ("PHEV 349.054 kr, 33 g CO2/km, 9,9 kWh",
         dict(afgiftspligtigvaerdi=349_054, reg_date=d, fuel_type="phev", co2=33, battery_kwh=9.9),
         91_505, 2.0),
        ("Elbil 444.900 kr, 85,84 kWh",
         dict(afgiftspligtigvaerdi=444_900, reg_date=d, fuel_type="el", co2=0, battery_kwh=85.84),
         0, 0.5),
    ]
    fails = []
    for navn, kwargs, expected, tol in cases:
        got = regime_2021.beregn_afgift(**kwargs)
        ok = abs(got - expected) <= tol
        if not ok:
            fails.append((navn, expected, got))
        print(f"  {'OK  ' if ok else 'FAIL'} {navn}: beregnet {got:,.0f} kr, forventet {expected:,.0f} kr")
    assert not fails, f"V2: {len(fails)} afvigelse(r): {fails}"
    print("V2 bestået: offentliggjorte regneeksempler reproduceres.\n")


def smoke_test_alle_aar():
    """Afgiften kan beregnes for alle år 2021-2026 og er ikke-negativ og voksende i pris."""
    fails = []
    for year in range(2021, 2027):
        d = datetime.date(year, 7, 1)
        for fuel, kwargs in [("benzin", dict(co2=120.0)),
                             ("diesel", dict(co2=110.0)),
                             ("el", dict(co2=0.0, battery_kwh=60.0)),
                             ("phev", dict(co2=30.0, battery_kwh=12.0))]:
            a1 = regime_2021.beregn_afgift(200_000, d, fuel, **kwargs)
            a2 = regime_2021.beregn_afgift(400_000, d, fuel, **kwargs)
            if not (a1 >= 0 and a2 >= a1):
                fails.append((year, fuel, a1, a2))
    assert not fails, f"Smoke: {len(fails)} afvigelse(r): {fails}"
    print("Smoke-test bestået: 2021-2026, alle drivmidler, afgift >= 0 og voksende i pris.\n")


def test_v4_tjekliste():
    """Printer tjeklisten over antagelser, der skal kontrolleres manuelt."""
    print("Antagelser til manuel kontrol (TO_VERIFY):")
    for mod in (regime_2007_2017, regime_2017_2020, regime_2021):
        to_verify = getattr(mod, "TO_VERIFY", None)
        if not to_verify:
            print(f"  ({mod.__name__.rsplit('.', 1)[-1]}: ingen TO_VERIFY-attribut)")
            continue
        for entry in to_verify:
            regime, hvad = entry[0], entry[1]
            kilde = entry[2] if len(entry) > 2 else "(ingen kilde angivet)"
            print(f"  [ ] {regime}: {hvad}\n        Kilde: {kilde}")
    print()


if __name__ == "__main__":
    print("=== V1: regulerede satser mod offentliggjorte værdier ===")
    test_v1_regulerede_satser()
    print("=== V2: offentliggjorte regneeksempler (LeasePlan 2021) ===")
    test_v2_eksempler()
    print("=== Smoke-test ===")
    smoke_test_alle_aar()
    print("=== V4: tjekliste ===")
    test_v4_tjekliste()
    print("Alle automatiske valideringer bestået.")