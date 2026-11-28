"""
Personskattelovens § 20: regulering af beløbsgrænser i skattelovgivningen.

Beløbsgrænser i registreringsafgiftsloven er fastsat som grundbeløb i 2010-niveau
og opreguleres årligt med reguleringstallet. Reguleringstallet forhøjes hvert år
med 2,0 pct. plus/minus tilpasningsprocenten for finansåret (satsreguleringsloven).
De regulerede beløb oprundes til nærmeste kronebeløb, der kan deles med 100
(PSL § 20, stk. 3).

Reguleringen var suspenderet 2011-2013 (Genopretningspakken), og 2010 er basisåret,
så nominelle beløb 2010-2013 = grundbeløb.

Kilde (reguleringstal): https://skm.dk/tal-og-metode/satser/skattehistorik/reguleringstallet-i-psl-20-en-historisk-oversigt
"""
import math

REGULERINGSTAL = {
    2010: 100.0,
    2011: 100.0,  # suspenderet
    2012: 100.0,  # suspenderet
    2013: 100.0,  # suspenderet
    2014: 101.8,
    2015: 103.3,
    2016: 104.7,
    2017: 107.0,
    2018: 109.4,
    2019: 111.8,
    2020: 114.3,
    2021: 116.9,
    2022: 118.3,
    2023: 121.8,
    2024: 126.1,
    2025: 131.0,
    2026: 137.3,
}

# Normsats for reguleringstallets årlige forhøjelse, PSL § 20 (2,0 pct. + tilpasnings-
# procenten, som her antages 0). Bruges til at fremskrive ud over sidste offentliggjorte år.
DEFAULT_VAEKST = 1.02

SUPPORTED_YEARS = range(2010, 2051)

# Fremskriv reguleringstallet fra sidste kendte år til og med SUPPORTED_YEARS med 2,0 pct. p.a.
# Indsæt faktiske tal i REGULERINGSTAL ovenfor, efterhånden som de offentliggøres (skm.dk).
for _aar in SUPPORTED_YEARS:
    if _aar not in REGULERINGSTAL:
        REGULERINGSTAL[_aar] = round(REGULERINGSTAL[_aar - 1] * DEFAULT_VAEKST, 1)


def regulated(grundbeloeb: float, year: int, round_to: int = 100) -> int:
    """
    Nominelt beløb for året: grundbeløb (2010-niveau) × reguleringstal/100, oprundet.

    round_to=100 for beløbsgrænser (PSL § 20, stk. 3: oprundes til nærmeste 100 kr).
    round_to=1 for kr/g-satser (fx CO2-tillæg), der oprundes til nærmeste hele kr
    (verificeret mod offentliggjorte satser 2021-2026, fx 213,5 × 1,169 = 249,6 → 250).
    """
    if year not in REGULERINGSTAL:
        raise ValueError(
            f"Intet reguleringstal for {year}. Tilføj det i psl20.REGULERINGSTAL "
            "(kilde: skm.dk, reguleringstallet i PSL § 20)."
        )
    return int(math.ceil(grundbeloeb * REGULERINGSTAL[year] / 100 / round_to) * round_to)
