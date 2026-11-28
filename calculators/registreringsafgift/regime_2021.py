"""
Registreringsafgift for personbiler fra 18. december 2020
(lov nr. 203 af 13. februar 2021, "grøn omstilling af vejtransporten", med senere ændringer).

Beregning:
  1) Afgiftspligtig værdi = pris inkl. moms minus batterifradrag (el/phev, t.o.m. 2024).
  2) Værdiafgift: 25 % / 85 % / 150 % med to skalaknæk (§20-reguleret).
  3) Minus bundfradrag til alle biler (§20-reguleret), dog mindst 0 kr.
  4) Plus CO2-tillæg (alle biler undtagen nulemissionsbiler; grænserne har eget reguleringstal).
  5) El (nulemission) og PHEV (lavemission, < 50 g CO2/km): betaler indfasningsprocent af
     punkt 2-4 og får derefter et yderligere bundfradrag; afgiften kan ikke blive negativ.

Bemærk:
  - PHEV'er betaler CO2-tillæg af deres udledning *inden* indfasningen (jf. LeasePlan-
    regneeksemplet 2021 og §20-rækken "CO2-tillæg til konventionelle biler og
    lavemissionsbiler"). Den gamle registration_tax.py udelod dette.
  - Indfasningsprocenter og el/phev-bundfradrag er diskretionære politiske valg, der
    fastsættes år for år (lovens "planlagte" forløb genforhandles løbende). Der
    ekstrapoleres derfor IKKE ud over sidste kendte år; nye år tilføjes manuelt i
    EL/PHEV-tabellerne, når satserne er vedtaget.

Kilder:
  - Registreringsafgiftsloven § 4 (grundbeløb og CO2-reguleringstal) og § 5 b-d.
  - skm.dk: Beløbsgrænser efter PSL § 20, årssiderne 2021-2026.
  - Faktaark "Afgiftsregler for personbiler" (Skatteministeriet, dec. 2020):
    https://skm.dk/media/Skatteministeriet/Tilg%C3%A6ngelighed_(pdf'er_der_er_gjort_tilg%C3%A6ngelige)/faktaark-afgiftsregler-for-personbiler-t.pdf
  - https://motorst.dk/erhverv/motorafgifter/registreringsafgift/betaling-af-og-satser-for-registreringsafgift
  - 2026-satser gælder, hvis lovforslag nr. 79 af 19. november 2025 vedtages.

  

TO_VERIFY = [
    ("regime_2021", "CO2-grænser 2022-2024 (beregnet af lovens reguleringstal: 121/155, 117/149, 113/144)",
     "Den juridiske vejledning E.A.8.1.5, årsudgaverne 2022-2024"),
    ("regime_2021", "CO2-reguleringstallets ordlyd i § 4, stk. 4 (1,00 i 2020-21; -0,033/år 2022-25; -0,011/år 2026-35)",
     "https://www.retsinformation.dk (gældende LBK af registreringsafgiftsloven)"),
    ("regime_2021", "PHEV indfasningsprocent 2022-2024 (45->65 antaget lineær: 50/55/60 pct.)",
     "Den juridiske vejledning E.A.8.1.7 / registreringsafgiftslovens § 5 c"),
    ("regime_2021", "El-bundfradrag 2022 (167.500 kr; 2023-2024 bekræftet af autobranchendanmark.dk)",
     "Den juridiske vejledning E.A.8.1.7"),
    ("regime_2021", "Batterifradrag 2022 (1.300 kr/kWh)",
     "quickimport.dk; tjek registreringsafgiftslovens § 5 b-c og E.A.8.1.7"),
    ("regime_2021", "Satser for 18.-31. december 2020 (her antaget 2020-§20-niveau og 2021-indfasning)",
     "Lov nr. 203 af 13/2 2021, ikrafttrædelses- og overgangsbestemmelser"),
]

"""



import math
from decimal import Decimal, ROUND_HALF_UP

import numpy as np

from . import psl20

PERIODE = ("2020-12-18", None) #TODO: Validér denne 

# --- Grundbeløb (2010-niveau), §20-regulerede --------------------------------
satser_ureguleret = {
    'basissatser': [
        (55_600,   0.25),       # 25 % op til dette knæk 
        (172_900,  0.85),       # 85 % op til dette knæk, 
        (float("inf"), 1.50),   # 150 % derover 
    ],

    # Trinbredder som i § 4, stk. 2 (ikke kumulerede grænser): de første 125 g, de næste 35 g, resten.
    'co2satser': [
        (125.0, 213.5),         # af de første 125 g betales 213,5 kr. pr. g CO2/km.
        (35.0, 427.0),          # af de næste 35 g ...
        (float('inf'), 812.0),  # og af resten ...
    ],

    "basisfradrag": 18_500, 
} 

# --- xxx-emissionsfradrag ----------------------------------------------------------
# Nedenstående er diskretionært fastsatte og skal derfor ikke $20 reguleres
# Fradraget i nedenstående udregnes som 
# max(0, factor*tax(afgiftspligtigvaerdi) - bundfradrag)
# -----------------------------------------------------------------------------------
"""" Gældende lov af LOV nr 1777 af 29/12/2025
§ 5 b. For biler, der udleder 0 g CO2 pr. km, og for el- og brændselscelledrevne motorcykler beregnes afgiften som 40 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a ved bilens eller motorcyklens anmeldelse til registrering, jf. dog stk. 2-6, fra og med den 18. december 2020 til og med den 31. december 2026, hvorefter procentdelen årligt stiger med 8 procentpoint til og med 2031, hvor der beregnes 80 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a. Ved bilens eller motorcyklens anmeldelse til registrering fra og med den 1. januar 2032 beregnes afgiften som 84 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a, hvorefter procentdelen årligt stiger med 4 procentpoint til og med 2036, hvor der beregnes 100 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a.

Stk. 2. For biler omfattet af § 4, stk. 1, nr. 2, gives der et fradrag i registreringsafgiften efter stk. 1 på 170.000 kr. ved bilens anmeldelse til registrering fra og med den 18. december 2020 til og med den 31. december 2021, 167.500 kr. i 2022, 165.000 kr. i 2023, 162.500 kr. fra og med den 1. januar 2024 til og med den 31. januar 2024, 165.500 kr. fra og med den 1. februar 2024 til og med den 31. december 2024, 165.500 kr. i 2025, 161.300 kr. i 2026, 152.200 kr. i 2027, 146.900 kr. i 2028, 141.600 kr. i 2029, 136.300 kr. i 2030, 130.900 kr. i 2031, 130.600 kr. i 2032, 134.800 kr. i 2033, 134.600 kr. i 2034 og 134.400 kr. i 2035. Fra og med 2036 udgør fradraget 137.000 kr. Fradraget kan dog maksimalt udgøre afgiften efter stk. 1.

"""
# Nulemissionsbiler  (0 g/km)
nulemission_fradrag = {
    2021: {"factor": 0.40, "fradrag": 170_000 },
    2022: {"factor": 0.40, "fradrag": 167_500 },
    2023: {"factor": 0.40, "fradrag": 165_000 },
    2024: {"factor": 0.40, "fradrag": 165_500 },  # lovens sats 1.-31. jan 162.500; 165.500 fra 1. feb 2024
    2025: {"factor": 0.40, "fradrag": 165_500 },
    2026: {"factor": 0.40, "fradrag": 161_300 },  #LOV nr 1777 af 29/12/2025 
    2027: {"factor": 0.48, "fradrag": 152_200 }, 
    2028: {"factor": 0.56, "fradrag": 146_900 },
    2029: {"factor": 0.64, "fradrag": 141_600 },
    2030: {"factor": 0.72, "fradrag": 136_300 },
    2031: {"factor": 0.80, "fradrag": 130_900 },
    2032: {"factor": 0.84, "fradrag": 130_600 },
    2033: {"factor": 0.88, "fradrag": 134_800 },
    2034: {"factor": 0.92, "fradrag": 134_600 },
    2035: {"factor": 0.96, "fradrag": 134_400 },
    #2036: {"factor": 1.00, "fradrag": 137_000 },
}

for year in range(2036, 2051): 
    nulemission_fradrag[year] = {"factor": 1.00, "fradrag": 137_000 }

# Lavemissionsbiler (PHEV, 0 < CO2 < 50 g/km).
""" Gældende lov 
§ 5 c. For biler, der udleder mere end 0 g CO2, men under 50 g CO2 pr. km, beregnes afgiften som 45 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a ved bilens anmeldelse til registrering, jf. dog stk. 2 og 3, fra og med den 18. december 2020 til og med den 31. december 2021, hvorefter procentdelen årligt stiger med 5 procentpoint til og med 2025, hvor der beregnes 65 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a. Ved bilens anmeldelse til registrering fra og med den 1. januar 2026 beregnes afgiften som 68 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a, hvorefter procentdelen årligt stiger med 3 procentpoint til og med 2030, hvor der beregnes 80 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a. Ved bilens anmeldelse til registrering fra og med den 1. januar 2031 beregnes afgiften som 84 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a, hvorefter procentdelen årligt stiger med 4 procentpoint til og med 2035, hvor der beregnes 100 pct. af registreringsafgiften efter §§ 4, 5 eller 5 a.

Stk. 2. Der gives et fradrag i registreringsafgiften efter stk. 1 på 50.000 kr. ved bilens anmeldelse til registrering fra og med den 18. december 2020 til og med den 31. december 2021, 48.750 kr. i 2022, 47.500 kr. i 2023, 46.250 kr. i 2024, 45.000 kr. i 2025, 43.000 kr. i 2026, 41.000 kr. i 2027, 39.000 kr. i 2028 og 37.000 kr. i 2029. Fra og med 2030 udgør fradraget 35.000 kr. Fradraget kan dog maksimalt udgøre afgiften efter stk. 1.
"""
# factor: § 5 c, stk. 1 — 45 pct. (2021), +5 pp/år til 65 pct. i 2025,
# 68 pct. i 2026, +3 pp/år til 80 pct. i 2030, 84 pct. i 2031, +4 pp/år til 100 pct. i 2035.
# fradrag: § 5 c, stk. 2 (35.000 kr. fra og med 2030).
lavemission_fradrag = {
    2021: {"factor": 0.45, "fradrag": 50_000},
    2022: {"factor": 0.50, "fradrag": 48_750},
    2023: {"factor": 0.55, "fradrag": 47_500},
    2024: {"factor": 0.60, "fradrag": 46_250},
    2025: {"factor": 0.65, "fradrag": 45_000},
    2026: {"factor": 0.68, "fradrag": 43_000},  # LOV nr 1777 af 29/12/2025
    2027: {"factor": 0.71, "fradrag": 41_000},
    2028: {"factor": 0.74, "fradrag": 39_000},
    2029: {"factor": 0.77, "fradrag": 37_000},
    2030: {"factor": 0.80, "fradrag": 35_000},
    2031: {"factor": 0.84, "fradrag": 35_000},
    2032: {"factor": 0.88, "fradrag": 35_000},
    2033: {"factor": 0.92, "fradrag": 35_000},
    2034: {"factor": 0.96, "fradrag": 35_000},
    2035: {"factor": 1.00, "fradrag": 35_000},
}

for year in range(2036, 2051): 
    lavemission_fradrag[year] = {"factor": 1.00, "fradrag": 35_000}

# --- Batterifradrag ----------------------------------------------------------
# Tillæg til fradraget i den afgiftspligtige værdi for biler med batteri.
# Sats pr. kWh batterikapacitet, dog højst 45 kWh. Udfaset fra 2025 (0 kr).

batterifradrag = {
    2021: (45, 1_700), 
    2022: (45, 1_300), 
    2023: (45, 900), 
    2024: (45, 500),
    2025: (45, 0),
    2026: (45, 0),
}

for year in range(2027, 2051): 
    batterifradrag[year] = (45, 0)

# --- CO2-grænser: eget reguleringstal, jf. registreringsafgiftslovens § 4, stk. 4 ---
# BEMÆRK: Beløbet reguleres efter §20 men satsen reguleres af nedenstående
# Stk. 4. Grænseværdierne for CO2-udledning, der er angivet i stk. 2, reguleres med et reguleringstal. 

# Reguleringstallet udgør 1,00 i årene 2020 og 2021 og nedsættes med 
#  0,033 årligt i hvert af årene 2022-2025 
#  0,011 i hvert af årene 2026-2035,
# Fra og med 2036 anvendes de samme grænseværdier som for 2035. 
# afrundes til nærmeste hele gram.
# Grænseværdierne "angivet i stk. 2" er trinbredderne 125 g og 35 g; de reguleres og afrundes
# hver for sig (160 g er kun summen i 2021). Fx 2023: 117 + 33 = 150 g, ikke round(160 x 0,934) = 149.
# Decimal, så halve gram (fx 125 x 0,868 = 108,5 i 2025) rundes op og ikke ned pga. float-fejl.

def _co2_reguleringstal(year: int) -> Decimal:
    # Decimal er added her for at fohindre float-fejl...
    if year <= 2021:
        return Decimal("1")
    return (Decimal("1") - Decimal("0.033") * min(year - 2021, 4) - Decimal("0.011") * max(min(year, 2035) - 2025, 0))


TRAIT_DEFAULTS = {
    "battery_kwh": {"el": 60.0, "phev": 12.0},
}

def reguler_satser(year, psl20_year) -> dict: 
    """Regulerer basissatser fra 'satser_ureguleret', basisfradrag og co2-satser til det givne år."""
    co2_reg = _co2_reguleringstal(year)
    afrund_gram = lambda g: g if math.isinf(g) else int(
        (Decimal(str(g)) * co2_reg).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    # Skalaknæk reguleres efter §20; procentsatserne er faste.
    basissatser = [
        (knaek if math.isinf(knaek) else psl20.regulated(knaek, psl20_year), sats)
        for knaek, sats in satser_ureguleret['basissatser']
    ]

    # CO2-trinbredderne reguleres og afrundes hver for sig efter § 4, stk. 4 og summeres til
    # kumulerede grænser (g/km); kr/g-beløbet reguleres efter §20 (hele kr).
    co2satser = []
    graense = 0
    for bredde, belob in satser_ureguleret['co2satser']:
        graense = bredde if math.isinf(bredde) else graense + afrund_gram(bredde)
        co2satser.append((graense, psl20.regulated(belob, psl20_year, round_to=1)))

    basisfradrag = psl20.regulated(satser_ureguleret['basisfradrag'], psl20_year)

    satser_reguleret = {
        'basissatser': basissatser,
        'co2satser': co2satser, 
        'basisfradrag': basisfradrag,
    }

    return satser_reguleret


def trinvis_afgift(value: float, satser: list) -> float:
    """Progressiv trinafgift: summen af sats gange bredden af hvert trin op til 'value'.

    Generel over satstabeller på formen [(øvre grænse, sats), ...] med stigende grænser
    (sidste grænse typisk float('inf')). Bruges både til værdiafgiften
    (value = afgiftspligtig værdi, satser = basissatser) og til CO2-tillægget
    (value = g CO2/km, satser = co2satser).
    """
    total = 0.0
    forrige = 0.0
    for graense, sats in satser:
        bredde = min(value, graense) - forrige
        if bredde <= 0:
            break
        total += bredde * sats
        forrige = graense
    return total

def _er_nulemission(co2, fuel_type):
    return np.isclose(co2,0) and fuel_type == 'el' 
    
def _er_lavemission(co2, fuel_type):
    return co2 < 50 and fuel_type == 'phev'

def beregn_kwh_fradrag(battery_kwh, year, co2, fuel_type):
    if _er_nulemission(co2, fuel_type) or _er_lavemission(co2, fuel_type):
        max_kwh, sats = batterifradrag[year]
        kwh_fradrag = min(battery_kwh, max_kwh)  * sats  
    else: 
        kwh_fradrag = 0.0
    return kwh_fradrag

def beregn_emissions_fradrag(year, co2, fuel_type):
    if _er_nulemission(co2, fuel_type):
        factor, emissionsfradrag = nulemission_fradrag[year]['factor'], nulemission_fradrag[year]['fradrag']
    elif _er_lavemission(co2, fuel_type):
        factor, emissionsfradrag = lavemission_fradrag[year]['factor'], lavemission_fradrag[year]['fradrag']
    else:
        factor, emissionsfradrag = 1.0, 0.0

    return factor, emissionsfradrag


class NaNInAfgiftError(ArithmeticError):
    """NaN i en mellemregning, som ellers ville blive slugt af max(0.0, nan) = 0.0."""

def validate_terms(**terms):
    nans = [navn for navn, x in terms.items() if math.isnan(x)]
    if nans:
        raise NaNInAfgiftError(f"NaN i mellemregning: {nans}, alle led: {terms}")

def beregn_afgift(
    afgiftspligtigvaerdi: float,
    reg_date,
    fuel_type: str,
    co2: float = None,
    kml: float = None,
    psl20_year: int = None,
    battery_kwh: float = None,
    **traits,
) -> float:
    """
    Registreringsafgift i kr for en personbil registreret 18.12.2020 eller senere.

    afgiftspligtigvaerdi: Pris inkl. moms, før registreringsafgift (kr).
    fuel_type:    'benzin', 'diesel', 'el' eller 'phev'.
    co2:          WLTP-udledning i g/km (kræves; 0 for el, 0-50 for phev).
    kml:          bruges ikke i dette regime (CO2-tillægget afløste km/l-fradraget).
    battery_kwh:  batterikapacitet, bruges til batterifradraget t.o.m. 2024
                  (default: typisk bil, jf. TRAIT_DEFAULTS).
    """

    psl20_year = psl20_year if psl20_year is not None else reg_date.year
    year = reg_date.year

    satser_reguleret = reguler_satser(year=year, psl20_year=psl20_year)
    
    # Basal registreringsafgift:
    kwh_fradrag = beregn_kwh_fradrag(battery_kwh, year, co2, fuel_type) 
    afgiftspligtigvaerdi_efter_evt_fradrag = afgiftspligtigvaerdi- kwh_fradrag
    base = trinvis_afgift(afgiftspligtigvaerdi_efter_evt_fradrag, satser_reguleret['basissatser'])
    basisfradrag = satser_reguleret['basisfradrag']
    
    # CO2-tillæg
    co2_tillaeg = trinvis_afgift(co2, satser_reguleret['co2satser'])

    # hvis PHEV eller BEV
    factor, emissionsfradrag = beregn_emissions_fradrag(year, co2, fuel_type)

    # Validering 
    validate_terms(base=base, co2_tillaeg=co2_tillaeg, basisfradrag=basisfradrag,
                factor=factor, emissionsfradrag=emissionsfradrag)    

    # Basal udregning    
    afgift = max(factor * max(0.0, base + co2_tillaeg - basisfradrag) - emissionsfradrag, 0.0)       
    
    return afgift
