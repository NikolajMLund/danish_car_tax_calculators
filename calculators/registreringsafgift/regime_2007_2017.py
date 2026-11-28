"""
Registreringsafgift for personbiler 2010 - 2. oktober 2017
(strukturen fra 2007-omlægningen, lov nr. 541 af 6/6 2007; implementeret fra 2010,
da §20-grundbeløbene er i 2010-niveau og modellen ikke dækker ældre årgange).

Beregning:
  1) Afgiftspligtig værdi = pris inkl. moms minus værdifradrag for sikkerhedsudstyr
     (airbags 3-6, ABS, ESP, 5 stjerner i Euro NCAP) og minus batterifradrag (el, fra 2017).
  2) Værdiafgift: 105 % op til skalaknækket (§20-reguleret), 180 % derover.
     - Topsatsen nedsat til 150 % ved finanslovsaftalen for 2016.
     - Skalaknækket forhøjet (grundbeløb 79.000 -> 99.600 kr) ved finanslovsaftalen for 2017.
  3) Fradrag/tillæg i afgiften for brændstoføkonomi: 4.000 kr pr. km/l over
     16 km/l (benzin) / 18 km/l (diesel); tillæg 1.000 kr pr. km/l under grænsen.
  4) Fradrag i afgiften for selealarmer (200 kr, maks. 3).
  5) El: afgiftsfritaget t.o.m. 2015; fra 2016 indfasning på 20 % af beregnet afgift
     minus bundfradrag 10.000 kr; fra 2017 desuden batterifradrag 1.700 kr/kWh (maks. 45 kWh).
  6) PHEV: konventionel afgiftsberigtigelse i hele perioden (med blended km/l).

Kilder:
  - skm.dk: Beløbsgrænser efter PSL § 20 (skalaknæk 79.000 kr i 2010-2014, 81.700 kr
    i 2015, 82.800 kr i 2016, 84.600 kr primo 2017; nyt grundbeløb 99.600 kr -> 106.600 kr i 2017).
  - Lov nr. 1892 af 29/12 2015 (FL16: 180 -> 150 pct.), § 2, stk. 2: virkning fra 20/11 2015.
  - Lov nr. 40 af 11/1 2017 (FL17, L 93 2016-17: forhøjet skalaknæk), § 2, stk. 2: virkning fra 22/11 2016.
  - Lov nr. 1889 af 29/12 2015 (indfasning af el-biler fra 2016) og lov nr. 687 af
    8/6 2017 (fastholdt 20 pct., batterifradrag).
  - Registreringsafgiftsloven § 3, stk. 2 (LBK nr. 1112 af 21/9 2010; LBK nr. 1062 af 7/9 2017):
    200 kr pr. selealarm, maks. 3.
  - Registreringsafgiftsloven § 8, stk. 7 (LBK nr. 29 af 10/1 2014; LBK nr. 1062 af 7/9 2017):
    NCAP-fradrag 2.000 kr i den afgiftspligtige værdi. Uændret af alle ændringslove 2014-2017;
    forhøjet til 8.000 kr ved lov nr. 1195 af 15/11 2017 § 1, nr. 38, med virkning fra 3/10 2017.
"""
from datetime import date

from . import psl20

PERIODE = ("2010-01-01", "2017-10-02")

# --- Grundbeløb (2010-niveau), §20-reguleret ---------------------------------
SKALAKNAEK_GRUND_FOER_FL17 = 79_000   # 105 % op til knækket, 180/150 % derover
SKALAKNAEK_GRUND_EFTER_FL17 = 99_600  # forhøjet ved FL17 (106.600 kr i 2017)

# Virkningsdatoer for ændringer inden for regimet (se Kilder):
TOPSATS_150_FRA = date(2015, 11, 20)   # FL16: 180 -> 150 pct.
KNAEK_FORHOEJET_FRA = date(2016, 11, 22)  # FL17: grundbeløb 79.000 -> 99.600 kr

# --- Faste nominelle beløb (ikke §20-regulerede) ------------------------------
# Fradrag/tillæg i afgiften for brændstoføkonomi (km/l, NEDC)
KML_GRAENSE = {"benzin": 16.0, "diesel": 18.0}  # km/l
KML_FRADRAG_PR_KML = 4_000  # kr pr. km/l over grænsen
KML_TILLAEG_PR_KML = 1_000  # kr pr. km/l under grænsen

# Fradrag i afgiften for sikkerhedsudstyr
SELEALARM_FRADRAG = 200    # kr pr. stk., maks. 3
SELEALARM_MAKS = 3

# Fradrag i den afgiftspligtige værdi for sikkerhedsudstyr (fast nominelt)
AIRBAG_FRADRAG = 1_280       # kr pr. airbag ud over de to første, maks. airbag 3-6
AIRBAG_MAKS_ANTAL = 6
ABS_FRADRAG = 3_750          # kr
ESP_FRADRAG = 2_500          # kr
NCAP5_FRADRAG = 2_000        # kr, 5 stjerner i Euro NCAP (8.000 kr fra 3/10 2017, se regime_2017_2020)

# El-biler: fritaget t.o.m. 2015; derefter indfasning (politisk fastholdt på 20 pct.)
EL = {
    2016: {"factor": 0.20, "bundfradrag": 10_000, "batterifradrag_kr_pr_kwh": 0},
    2017: {"factor": 0.20, "bundfradrag": 10_000, "batterifradrag_kr_pr_kwh": 1_700},
}
BATTERIFRADRAG_MAKS_KWH = 45.0

# Era-typiske traits for en ny bil i perioden (kan overstyres pr. kald).
TRAIT_DEFAULTS = {
    "airbags": 6,
    "abs_brakes": True,
    "esp": True,
    "ncap_5_stars": True,
    "selealarmer": 3,
    "battery_kwh": {"el": 30.0, "phev": 9.0},  # typisk batteri i perioden
    "kml_el": 60.0,  # benzinækvivalent km/l (91,25 Wh/km pr. l/100km)
}

TO_VERIFY = [
    ("regime_2007_2017", "Km/l-grænser 16/18 km/l og fradrag 4.000 / tillæg 1.000 kr i hele perioden",
     "Den juridiske vejledning E.A.8.1.4 (historiske udgaver); registreringsafgiftslovens § 4, stk. 2-3 (historisk)"),
    ("regime_2007_2017", "Værdifradrag for sikkerhedsudstyr (airbag 1.280 kr [3.-6.], ABS 3.750 kr, ESP 2.500 kr)",
     "E.A.8.1.4, historiske udgaver (gjaldt biler med færre airbags/ældre udstyr; tjek evt. radiofradragets afskaffelse)"),
    ("regime_2007_2017", "El-bilers fritagelse t.o.m. 31/12 2015 og indfasning 20 pct. + 10.000 kr fra 2016",
     "Lov nr. 1889 af 29/12 2015; lov nr. 687 af 8/6 2017; E.A.8.1.7"),
    ("regime_2007_2017", "Batterifradrag for el i 2017 (1.700 kr/kWh, evt. med tilbagevirkende kraft fra 1/1 2017)",
     "Lov nr. 687 af 8/6 2017"),
]


def params(year: int, reg_date) -> dict:
    """Nominelle parametre på en given registreringsdato (2010 - 2/10 2017)."""

    knaek_grund = (SKALAKNAEK_GRUND_FOER_FL17 if reg_date < KNAEK_FORHOEJET_FRA
                   else SKALAKNAEK_GRUND_EFTER_FL17)
    return {
        "skalaknaek": psl20.regulated(knaek_grund, year),
        "rates": (1.05, 1.80 if reg_date < TOPSATS_150_FRA else 1.50),
        "el": EL.get(year),  # None = afgiftsfritaget (t.o.m. 2015)
    }


def _vaerdifradrag(airbags, abs_brakes, esp, ncap_5_stars) -> float:
    """Fradrag i den afgiftspligtige værdi for sikkerhedsudstyr."""
    fradrag = AIRBAG_FRADRAG * max(0, min(airbags, AIRBAG_MAKS_ANTAL) - 2)
    if abs_brakes:
        fradrag += ABS_FRADRAG
    if esp:
        fradrag += ESP_FRADRAG
    if ncap_5_stars:
        fradrag += NCAP5_FRADRAG
    return fradrag


def _afgift_konventionel(taxable: float, p: dict, fuel_for_kml: str, kml: float,
                         selealarmer: int) -> float:
    """Fuld afgift før evt. el-indfasning."""
    lav, hoej = p["rates"]
    knaek = p["skalaknaek"]
    tax = lav * min(taxable, knaek) + hoej * max(0.0, taxable - knaek)

    if kml is None:
        raise ValueError("kml skal angives for biler i 2010-2017-regimet (brændstoføkonomifradrag).")
    graense = KML_GRAENSE[fuel_for_kml]
    if kml >= graense:
        tax -= KML_FRADRAG_PR_KML * (kml - graense)
    else:
        tax += KML_TILLAEG_PR_KML * (graense - kml)

    tax -= SELEALARM_FRADRAG * min(selealarmer, SELEALARM_MAKS)

    return max(0.0, tax)


def beregn_afgift(
    pretax_price: float,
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
    Registreringsafgift i kr for en personbil registreret 1/1 2010 - 2/10 2017.

    pretax_price: pris inkl. moms, før registreringsafgift (kr).
    fuel_type:    'benzin', 'diesel', 'el' eller 'phev' (phev = konventionel m. blended km/l).
    kml:          brændstoføkonomi i km/l (NEDC) - kræves for benzin/diesel/phev.
    battery_kwh:  batterikapacitet for el (kun relevant for batterifradraget i 2017).
    Sikkerhedstraits (default: typisk udstyret ny bil, jf. TRAIT_DEFAULTS):
      airbags, abs_brakes, esp, ncap_5_stars, selealarmer.
    """
    if fuel_type not in ("benzin", "diesel", "el", "phev"):
        raise ValueError(f"Ukendt fuel_type '{fuel_type}'. Brug 'benzin', 'diesel', 'el' eller 'phev'.")

    year = psl20_year if psl20_year is not None else reg_date.year

    p = params(year, reg_date)

    if fuel_type == "el" and p["el"] is None:
        return 0.0  # afgiftsfritaget t.o.m. 2015

    airbags = TRAIT_DEFAULTS["airbags"] if airbags is None else airbags
    abs_brakes = TRAIT_DEFAULTS["abs_brakes"] if abs_brakes is None else abs_brakes
    esp = TRAIT_DEFAULTS["esp"] if esp is None else esp
    ncap_5_stars = TRAIT_DEFAULTS["ncap_5_stars"] if ncap_5_stars is None else ncap_5_stars
    selealarmer = TRAIT_DEFAULTS["selealarmer"] if selealarmer is None else selealarmer

    taxable = max(0.0, pretax_price - _vaerdifradrag(airbags, abs_brakes, esp, ncap_5_stars))

    if fuel_type == "el":
        el = p["el"]
        if el["batterifradrag_kr_pr_kwh"] > 0:
            if battery_kwh is None:
                battery_kwh = TRAIT_DEFAULTS["battery_kwh"]["el"]
            taxable = max(0.0, taxable - el["batterifradrag_kr_pr_kwh"] * min(battery_kwh, BATTERIFRADRAG_MAKS_KWH))
        if kml is None:
            kml = TRAIT_DEFAULTS["kml_el"]
        afgift = _afgift_konventionel(taxable, p, "benzin", kml, selealarmer)
        return max(0.0, afgift * el["factor"] - el["bundfradrag"])

    fuel_for_kml = "benzin" if fuel_type == "phev" else fuel_type
    return _afgift_konventionel(taxable, p, fuel_for_kml, kml, selealarmer)
