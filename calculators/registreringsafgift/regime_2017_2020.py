"""
Registreringsafgift for personbiler 3. oktober 2017 - 17. december 2020
(lov nr. 1195 af 14/11 2017, "Omlægning af registreringsafgiften", med virkning fra
fremsættelsen 3. oktober 2017; afløst af CO2-systemet med virkning fra 18. december 2020).

Beregning:
  1) Afgiftspligtig værdi = pris inkl. moms minus batterifradrag (el/phev) og minus
     værdifradrag for sikkerhedsudstyr (airbags 3-6, ABS, ESP).
  2) Værdiafgift: 85 % op til skalaknækket (§20-reguleret), 150 % derover.
  3) Fradrag/tillæg i afgiften for brændstoføkonomi: 4.000 kr pr. km/l over
     20 km/l (benzin) / 22 km/l (diesel); tillæg 6.000 kr pr. km/l under grænsen.
  4) Fradrag i afgiften for 5 stjerner i Euro NCAP (8.000 kr) og selealarmer
     (1.000 kr pr. stk., maks. 3).
  6) El (og PHEV fra 2017): betaler indfasningsprocent (20 %) af den beregnede afgift
     og får derefter et bundfradrag; afgiften kan ikke blive negativ.
Strukturen følger regime_2021 (satser_ureguleret -> reguler_satser, trinvis_afgift,
_er_nulemission/_er_lavemission, beregn_kwh_fradrag, beregn_emissions_fradrag,
beregn_afgift), men med dette regimes km/l-fradrag, sikkerhedsfradrag og mindsteafgift.

Kilder:
  - Faktaark "Afgiftsregler for personbiler" (Skatteministeriet, dec. 2020), kolonnen
    "Gældende regler (2020)": 85/150 pct., knæk 197.700 kr (2020), km/l-grænser 20/22,
    fradrag 4.000 / tillæg 6.000 kr, NCAP 8.000 kr, selealarm 1.000 kr (maks. 3),
    batterifradrag 1.700 kr/kWh (maks. 45 kWh), indfasning 20 pct., el/phev-bundfradrag
    40.000 kr, mindsteafgift 20.000 kr.
  - skm.dk: Beløbsgrænser efter PSL § 20 (skalaknæk-grundbeløb 172.900 kr:
    185.100/189.200/193.400/197.700 kr i 2017-2020).
  - Lov nr. 1195 af 14/11 2017 og lov om ændring vedr. el-/pluginhybridbiler
    (indfasning fastholdt på 20 pct.; retroaktivt i hele 2017).
"""
import math

from . import psl20

PERIODE = ("2017-10-03", "2020-12-17")

# --- Grundbeløb (2010-niveau), §20-reguleret ---------------------------------
satser_ureguleret = {
    'basissatser': [
        (172_900, 0.85),        # 85 % op til skalaknækket (185.100 kr i 2017)
        (float('inf'), 1.50),   # 150 % derover
    ],
}


# --- Faste nominelle beløb (ikke §20-regulerede) ------------------------------
# minimumsfastsat afgift
minimumsafgift = 20_000

# Fradrag/tillæg i afgiften for brændstoføkonomi (km/l, NEDC)
# fradrag gives for hver km/l over graensen; tillaeg gives for km/l under graensen.
kml_fradrag_tillaeg = {
    'benzin': {
        'graense': 20.0,  
        'over': -4_000,  
        'under': 6_000,
    },
    'diesel': {
        'graense': 22.0, 
        'over': -4_000,
        'under': 6_000,
    }
}

# Fradrag i afgiften for sikkerhedsudstyr
fradrag_sikerhedsudstyr = {
    'ncap5': lambda ncap5_true: 8_000 if ncap5_true else 0,
    'airbag': lambda nairbags: 1_280 * min(max(0,nairbags-2),4) - (nairbags == 0) * 7_450 -(nairbags == 1) * 3_725 , # kr pr. airbag ud over de to første, maks. airbag 3-6 
    'selealarm': lambda nselealarmer: 1_000 * max(min(nselealarmer, 3),0), # fradrag pr sele dog maks for 3 selealarmer. 
    #'abs': lambda abs_true: 3_750 if abs_true else 0, 
    #'esp': lambda esp_true: 2_500 if esp_true else 0,
}

# --- Emissionsfradrag (diskretionære, ikke §20-regulerede) --------------------
# Indfasningen blev politisk fastholdt på 20 pct. i hele perioden; bundfradraget
# hævet fra 10.000 kr til 40.000 kr fra 2019.
# Nulemissionsbiler (el)
nulemission_fradrag = {
    2017: {"factor": 0.20, "fradrag": 10_000}, 
    2018: {"factor": 0.20, "fradrag": 10_000},
    2019: {"factor": 0.20, "fradrag": 40_000},
    2020: {"factor": 0.20, "fradrag": 40_000},
}
# Lavemissionsbiler (PHEV) - omfattet af ordningen fra 2018; 2017 = konventionel.
lavemission_fradrag = { 
    2017: {'factor': 0.20, "fradrag": 10_000}, # finurligt nok var satsen faktisk 0.4 frem til juni hvor lov https://info.skat.dk/data.aspx?oid=2248784 blev indført og tilbagevirkende satte satsen til 0.2.
    2018: {"factor": 0.20, "fradrag": 10_000},
    2019: {"factor": 0.20, "fradrag": 40_000},
    2020: {"factor": 0.20, "fradrag": 40_000},
}

# --- Batterifradrag ----------------------------------------------------------
# 1.700 kr/kWh, maks. 45 kWh, i hele perioden. Format som regime_2021: {år: (maks_kwh, sats)}.
batterifradrag = {
    2017: (45, 1_700),
    2018: (45, 1_700),
    2019: (45, 1_700),
    2020: (45, 1_700),
}

# Era-typiske traits for en ny bil 2017-2020 (kan overstyres pr. kald):
# stort set alle nybiler havde 6+ airbags, ABS, ESP, 5 NCAP-stjerner og selealarmer.
TRAIT_DEFAULTS = {
    "airbags": 6,
    "abs_brakes": True,
    "esp": True,
    "ncap_5_stars": True,
    "selealarmer": 3,
    "battery_kwh": {"el": 40.0, "phev": 10.0},  # typisk batteri i perioden
    # Benzinækvivalent km/l for el-biler (elforbrug omregnes via 91,25 Wh/km pr. l/100km;
    # fx 150 Wh/km -> ca. 61 km/l). Det store km/l-fradrag er hovedårsagen til, at
    # el-biler var næsten afgiftsfri før 2021.
    "kml_el": 91.25/230 * 100, # 40 km/l approx. 
}

TO_VERIFY = [
    ("regime_2017_2020", "Km/l-fradrag/-tillæg: 4.000/6.000 kr men gælder dette også for elbiler og PHEV biler?"),
]


def reguler_satser(year) -> dict:
    """Regulerer basissatser (skalaknæk) efter §20 til det givne år."""
    # Skalaknæk reguleres efter §20; procentsatserne er faste.
    basissatser = [
        (knaek if math.isinf(knaek) else psl20.regulated(knaek, year), sats)
        for knaek, sats in satser_ureguleret['basissatser']
    ]
    return {'basissatser': basissatser}


def trinvis_afgift(value: float, satser: list) -> float:
    """Progressiv trinafgift: summen af sats gange bredden af hvert trin op til 'value'.

    Generel over satstabeller på formen [(øvre grænse, sats), ...] med stigende grænser
    (sidste grænse typisk float('inf')). Bruges til værdiafgiften (value = afgiftspligtig
    værdi, satser = basissatser).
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


def _er_nulemission(fuel_type):
    return fuel_type == 'el'


def _er_lavemission(year, fuel_type):
    # PHEV er først omfattet af indfasningen fra 2018 (2017 = konventionel).
    return fuel_type == 'phev' and lavemission_fradrag.get(year) is not None


def beregn_kwh_fradrag(battery_kwh, year, fuel_type):
    """Batterifradrag i den afgiftspligtige værdi for el og (fra 2018) phev."""
    if _er_nulemission(fuel_type) or _er_lavemission(year, fuel_type):
        if battery_kwh is None:
            battery_kwh = TRAIT_DEFAULTS["battery_kwh"][fuel_type]
        max_kwh, sats = batterifradrag[year]
        return min(battery_kwh, max_kwh) * sats
    return 0.0


def beregn_emissions_fradrag(year, fuel_type):
    """Indfasningsprocent (factor) og bundfradrag i afgiften for el/phev.

    Konventionelle bilerfår (1.0, 0.0), dvs. ingen indfasning.
    """
    if _er_nulemission(fuel_type):
        d = nulemission_fradrag[year]
        return d['factor'], d['fradrag']
    elif _er_lavemission(year, fuel_type):
        d = lavemission_fradrag[year]
        return d['factor'], d['fradrag']
    else:
        return 1.0, 0.0


def _sikkerhedsfradrag_afgiftspligtivaerdi(nairbags, ncap5) -> float:
    """Fradrag i den afgiftspligtige værdi for sikkerhedsudstyr."""

    fradrag = (
        fradrag_sikerhedsudstyr["ncap5"](ncap5)
        + fradrag_sikerhedsudstyr["airbag"](nairbags)
    )

    return fradrag
def _fradrag_selealarmer(nselealarmer):
        return fradrag_sikerhedsudstyr["selealarm"](nselealarmer)


def _kml_tillaeg(kml, fuel_type):
    if fuel_type in ('diesel','benzin'):
        _tillaegstabel=kml_fradrag_tillaeg[fuel_type] 
    else:
        _tillaegstabel=kml_fradrag_tillaeg['benzin'] #phever og elbiler udregnes som om de var benzinbiler
         
    graense = _tillaegstabel['graense']
    under = _tillaegstabel['under']
    over = _tillaegstabel['over']

    if graense < kml: 
        tillaeg = (kml - graense) * over        #vil vaere negativt fordi over er negativ
    elif graense >= kml:
        tillaeg = (graense - kml)  * under
    return tillaeg

def beregn_afgift(
    afgiftspligtigvaerdi: float,
    reg_date,
    fuel_type: str,
    co2: float = None,
    kml: float = None,
    psl20_year: int = None,
    battery_kwh: float = None,
    airbags: int = None,
    abs_brakes: bool = None,
    esp: bool = None,
    ncap_5_stars: bool = None,
    selealarmer: int = None,
    **traits,
) -> float:
    """
    Registreringsafgift i kr for en personbil registreret 3/10 2017 - 17/12 2020.

    afgiftspligtigvaerdi: pris inkl. moms, før registreringsafgift (kr).
    fuel_type:    'benzin', 'diesel', 'el' eller 'phev'.
    co2:          bruges ikke i dette regime (afgiften er km/l-baseret).
    kml:          brændstoføkonomi i km/l (NEDC) - kræves for benzin/diesel/phev.
    battery_kwh:  batterikapacitet for el/phev (default: typisk bil, jf. TRAIT_DEFAULTS).
    Sikkerhedstraits (default: typisk udstyret ny bil, jf. TRAIT_DEFAULTS):
      airbags, abs_brakes, esp, ncap_5_stars, selealarmer.
    """
    if fuel_type not in ("benzin", "diesel", "el", "phev"):
        raise ValueError(f"Ukendt fuel_type '{fuel_type}'. Brug 'benzin', 'diesel', 'el' eller 'phev'.")

    psl20_year = psl20_year if psl20_year is not None else reg_date.year
    year = reg_date.year

    satser_reguleret = reguler_satser(psl20_year)

    airbags = TRAIT_DEFAULTS["airbags"] if airbags is None else airbags
    abs_brakes = TRAIT_DEFAULTS["abs_brakes"] if abs_brakes is None else abs_brakes
    esp = TRAIT_DEFAULTS["esp"] if esp is None else esp
    ncap5= TRAIT_DEFAULTS["ncap_5_stars"] if ncap_5_stars is None else ncap_5_stars
    selealarmer = TRAIT_DEFAULTS["selealarmer"] if selealarmer is None else selealarmer

    # Fradrag for sikkerhed og batterifradrag
    sikkerhedsfradrag_av = _sikkerhedsfradrag_afgiftspligtivaerdi(
        nairbags=airbags, ncap5=ncap5,
    )
    kwh_fradrag = beregn_kwh_fradrag(battery_kwh, year, fuel_type)
    

    # kml_tillaeg
    kml_tillaeg = _kml_tillaeg(kml=kml, fuel_type=fuel_type)

    # selealarmer
    selealarm_fradrag = _fradrag_selealarmer(nselealarmer=selealarmer)

    # hvis PHEV eller BEV
    factor, emissionsfradrag = beregn_emissions_fradrag(year, fuel_type)

    # Basal udregning - minimumsafgift 

    # Basal registreringsafgift:
    afgiftspligtigvaerdi_efter_evt_fradrag = afgiftspligtigvaerdi- kwh_fradrag - sikkerhedsfradrag_av
    base = trinvis_afgift(afgiftspligtigvaerdi_efter_evt_fradrag, satser_reguleret['basissatser'])

    afgift = max(
        factor * max(0.0, base) - emissionsfradrag  + kml_tillaeg 
    , minimumsafgift) - selealarm_fradrag
    
    return afgift