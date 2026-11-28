"""
Registreringsafgift for personbiler 2010 - 2. oktober 2017
(strukturen fra 2007-omlægningen, lov nr. 541 af 6/6 2007; implementeret fra 2010,
da §20-grundbeløbene er i 2010-niveau og modellen ikke dækker ældre årgange).

Beregning:
  1) Afgiftspligtig værdi = pris inkl. moms minus værdifradrag for sikkerhedsudstyr
     (airbags 3-6, ABS, ESP) og minus batterifradrag (el, fra 2017).
  2) Værdiafgift: 105 % op til skalaknækket (§20-reguleret), 180 % derover.
     - Topsatsen nedsat til 150 % ved finanslovsaftalen for 2016.
     - Skalaknækket forhøjet (grundbeløb 79.000 -> 99.600 kr) ved finanslovsaftalen for 2017.
  3) Fradrag/tillæg i afgiften for brændstoføkonomi: 4.000 kr pr. km/l over
     16 km/l (benzin) / 18 km/l (diesel); tillæg 1.000 kr pr. km/l under grænsen.
  4) Fradrag i afgiften for 5 stjerner i Euro NCAP og selealarmer (1.000 kr, maks. 3).
  5) El: afgiftsfritaget t.o.m. 2015; fra 2016 indfasning på 20 % af beregnet afgift
     minus bundfradrag 10.000 kr; fra 2017 desuden batterifradrag 1.700 kr/kWh (maks. 45 kWh).
  6) PHEV: konventionel afgiftsberigtigelse i hele perioden (med blended km/l).

Kilder:
  - skm.dk: Beløbsgrænser efter PSL § 20 (skalaknæk 79.000 kr i 2010-2014, 81.700 kr
    i 2015, 82.800 kr i 2016, 84.600 kr primo 2017; nyt grundbeløb 99.600 kr -> 106.600 kr i 2017).
  - Lov nr. 1892 af 29/12 2015 (FL16: 180 -> 150 pct.) og lov nr. 1554 af 13/12 2016
    (FL17: forhøjet skalaknæk) - virkningsdatoer skal verificeres, se TO_VERIFY.
  - Lov nr. 1889 af 29/12 2015 (indfasning af el-biler fra 2016) og lov nr. 687 af
    8/6 2017 (fastholdt 20 pct., batterifradrag).
"""
from datetime import date

from . import psl20

PERIODE = ("2010-01-01", "2017-10-02")

# --- Grundbeløb (2010-niveau), §20-reguleret ---------------------------------
SKALAKNAEK_GRUND_FOER_FL17 = 79_000   # 105 % op til knækket, 180/150 % derover
SKALAKNAEK_GRUND_EFTER_FL17 = 99_600  # forhøjet ved FL17 (106.600 kr i 2017)

# Virkningsdatoer for ændringer inden for regimet (se TO_VERIFY):
TOPSATS_150_FRA = date(2015, 11, 20)   # FL16: 180 -> 150 pct.
KNAEK_FORHOEJET_FRA = date(2016, 11, 15)  # FL17: grundbeløb 79.000 -> 99.600 kr
NCAP_8000_FRA = date(2016, 1, 1)       # NCAP-fradrag forhøjet 2.000 -> 8.000 kr (FL16)

# --- Faste nominelle beløb (ikke §20-regulerede) ------------------------------
# Fradrag/tillæg i afgiften for brændstoføkonomi (km/l, NEDC)
KML_GRAENSE = {"benzin": 16.0, "diesel": 18.0}  # km/l
KML_FRADRAG_PR_KML = 4_000  # kr pr. km/l over grænsen
KML_TILLAEG_PR_KML = 1_000  # kr pr. km/l under grænsen

# Fradrag i afgiften for sikkerhedsudstyr
NCAP5_FRADRAG_FOER = 2_000   # kr, t.o.m. 2015
NCAP5_FRADRAG_EFTER = 8_000  # kr, fra 2016 (FL16)
SELEALARM_FRADRAG = 1_000    # kr pr. stk., maks. 3
SELEALARM_MAKS = 3

# Fradrag i den afgiftspligtige værdi for sikkerhedsudstyr (fast nominelt)
AIRBAG_FRADRAG = 1_280       # kr pr. airbag ud over de to første, maks. airbag 3-6
AIRBAG_MAKS_ANTAL = 6
ABS_FRADRAG = 3_750          # kr
ESP_FRADRAG = 2_500          # kr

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
    ("regime_2007_2017", "Virkningsdato for topsats 180 -> 150 pct. (her antaget 20/11 2015, FL16-aftaledagen)",
     "Lov nr. 1892 af 29/12 2015, ikrafttrædelsesbestemmelsen"),
    ("regime_2007_2017", "Virkningsdato for forhøjet skalaknæk 79.000 -> 99.600 kr grundbeløb (her antaget 15/11 2016)",
     "Lov nr. 1554 af 13/12 2016, ikrafttrædelsesbestemmelsen"),
    ("regime_2007_2017", "Km/l-grænser 16/18 km/l og fradrag 4.000 / tillæg 1.000 kr i hele perioden",
     "Den juridiske vejledning E.A.8.1.4 (historiske udgaver); registreringsafgiftslovens § 4, stk. 2-3 (historisk)"),
    ("regime_2007_2017", "NCAP-fradrag 2.000 kr (t.o.m. 2015) / 8.000 kr (fra 2016) og virkningsdato",
     "FL16-aftalen; E.A.8.1.4"),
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
        "ncap5_fradrag": NCAP5_FRADRAG_FOER if reg_date < NCAP_8000_FRA else NCAP5_FRADRAG_EFTER,
        "el": EL.get(year),  # None = afgiftsfritaget (t.o.m. 2015)
    }


def _vaerdifradrag(airbags, abs_brakes, esp) -> float:
    """Fradrag i den afgiftspligtige værdi for sikkerhedsudstyr."""
    fradrag = AIRBAG_FRADRAG * max(0, min(airbags, AIRBAG_MAKS_ANTAL) - 2)
    if abs_brakes:
        fradrag += ABS_FRADRAG
    if esp:
        fradrag += ESP_FRADRAG
    return fradrag


def _afgift_konventionel(taxable: float, p: dict, fuel_for_kml: str, kml: float,
                         ncap_5_stars: bool, selealarmer: int) -> float:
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

    if ncap_5_stars:
        tax -= p["ncap5_fradrag"]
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

    taxable = max(0.0, pretax_price - _vaerdifradrag(airbags, abs_brakes, esp))

    if fuel_type == "el":
        el = p["el"]
        if el["batterifradrag_kr_pr_kwh"] > 0:
            if battery_kwh is None:
                battery_kwh = TRAIT_DEFAULTS["battery_kwh"]["el"]
            taxable = max(0.0, taxable - el["batterifradrag_kr_pr_kwh"] * min(battery_kwh, BATTERIFRADRAG_MAKS_KWH))
        if kml is None:
            kml = TRAIT_DEFAULTS["kml_el"]
        afgift = _afgift_konventionel(taxable, p, "benzin", kml, ncap_5_stars, selealarmer)
        return max(0.0, afgift * el["factor"] - el["bundfradrag"])

    fuel_for_kml = "benzin" if fuel_type == "phev" else fuel_type
    return _afgift_konventionel(taxable, p, fuel_for_kml, kml, ncap_5_stars, selealarmer)
