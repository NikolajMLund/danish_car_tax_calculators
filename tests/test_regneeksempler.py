"""
Offentliggjorte regneeksempler for registreringsafgift på nye personbiler, ét test pr. eksempel.

Kør fra danish_car_tax_calculators/:  python -m pytest tests/test_regneeksempler.py -v

Hver test dokumenterer kilde, inputs og det offentliggjorte regnestykke, så eksemplet
kan efterprøves uafhængigt af koden. Forventet værdi er kildens "samlet/endelig
registreringsafgift"; tolerancen på 1 kr dækker kildernes afrunding af mellemregninger.

Eksempler, hvor modellen afviger fra kilden pga. en kendt fejl i beregneren, er markeret
xfail(strict=True) med fejlen som begrundelse. De vises som XFAIL i outputtet og bliver
til FAILED (XPASS), når fejlen rettes, så markeringen kan fjernes.

Regimer:
  regime_2007_2017: 1/1 2010 - 2/10 2017 (105/180 pct., fra 20/11 2015 105/150 pct.)
  regime_2017_2020: 3/10 2017 - 17/12 2020 (85/150 pct., km/l-fradrag/-tillæg)
  regime_2021:      fra 18/12 2020 (25/85/150 pct., CO2-tillæg, bundfradrag, indfasning)
"""
import datetime

import pytest

from calculators.registreringsafgift import regime_2007_2017, regime_2017_2020, regime_2021

TOL = 1.0  # kr


def _tjek(beregnet, forventet, tol=TOL):
    besked = (f"beregnet {beregnet:,.1f} kr, offentliggjort {forventet:,.0f} kr, "
              f"afvigelse {beregnet - forventet:+,.1f} kr (tolerance {tol} kr)")
    print(besked)
    assert beregnet == pytest.approx(forventet, abs=tol), besked


# =============================================================================
# regime_2021 (fra 18. december 2020)
# =============================================================================

# --- Motorstyrelsen, vejledende beregningseksempler (juni 2021) --------------
# Kilde: Motorstyrelsen, "Eksempler på beregning af registreringsafgift på nye
# køretøjer indregistreret fra 18. december 2020", nyhedsbrev 11. juni 2021:
# https://info.skat.dk/data.aspx?oid=2302178
# 2021-satser: knæk 65.000 / 202.200 kr, CO2 250/500/950 kr/g ved 125/160 g,
# bundfradrag 21.700 kr.

def test_mst_2021_konventionel_benzin_350000_116g():
    """Motorstyrelsen 2021, "Beregning af ny konventionel personbil".

    Afgiftspligtig værdi 350.000 kr, 116 g CO2/km, ingen fradrag i værdien.
      25 % af 65.000                     16.250
      85 % af 65.000-202.200            116.620
      150 % af 202.200-350.000          221.700   -> 354.570
      CO2 116 g á 250 kr                 29.000
      Bundfradrag                       -21.700
      Endelig registreringsafgift       361.870 kr
    """
    beregnet = regime_2021.beregn_afgift(
        afgiftspligtigvaerdi=350_000, reg_date=datetime.date(2021, 7, 1),
        fuel_type="benzin", co2=116)
    _tjek(beregnet, 361_870)


def test_mst_2021_lavemission_phev_350000_39g_5_5kwh():
    """Motorstyrelsen 2021, "Beregning af ny lav-emissionsbil (personbil)".

    Brutto afgiftspligtig værdi 350.000 kr, 39 g CO2/km, batteri 5,5 kWh.
      Batterifradrag 1.700 x 5,5          -9.350  -> 340.650
      Skalaafgift                        340.545
      CO2 39 g á 250 kr                    9.750
      Bundfradrag                        -21.700  -> 328.595
      Indfasning 45 %                    147.868
      Ekstra bundfradrag (lav-emission)  -50.000
      Endelig registreringsafgift         97.868 kr
    """
    beregnet = regime_2021.beregn_afgift(
        afgiftspligtigvaerdi=350_000, reg_date=datetime.date(2021, 7, 1),
        fuel_type="phev", co2=39, battery_kwh=5.5)
    _tjek(beregnet, 97_868)


def test_mst_2021_nulemission_el_500000_45kwh():
    """Motorstyrelsen 2021, "Beregning af ny nul-emissionsbil (personbil)".

    Brutto afgiftspligtig værdi 500.000 kr, batteri 45 kWh.
      Batterifradrag 1.700 x 45          -76.500  -> 423.500
      Skalaafgift                        464.820
      Bundfradrag                        -21.700  -> 443.120
      Indfasning 40 %                    177.248
      Ekstra bundfradrag (nul-emission) -170.000
      Endelig registreringsafgift          7.248 kr
    """
    beregnet = regime_2021.beregn_afgift(
        afgiftspligtigvaerdi=500_000, reg_date=datetime.date(2021, 7, 1),
        fuel_type="el", co2=0, battery_kwh=45)
    _tjek(beregnet, 7_248)


# --- Den juridiske vejledning I.A.1.4.2, eksempel med 2023-satser ------------

@pytest.mark.xfail(strict=True, reason=(
    "Kendt fejl i regime_2021: CO2-grænsen for 2023 beregnes til 149 g (160 x 0,934 = 149,44), "
    "men Den juridiske vejledning anvender 117-150 g. 1 g for meget i 990 kr-trinnet giver +469 kr. "
    "Tilsvarende er 2024-grænsen 145 g i JV mod 144 g i modellen."))
def test_jv_2023_benzin_289752_180g():
    """Den juridiske vejledning I.A.1.4.2, "Brugte personbiler og motorcykler", kolonnen "Bil som ny".

    Kilde: https://info.skat.dk/data.aspx?oid=1947291
    ("Regnestykket er lavet med udgangspunkt i satserne for 2023").
    Pris på gaden 600.000 kr, heraf afgiftspligtig værdi 289.752 kr, 180 g CO2/km.
      25 % af 67.800                      16.950
      85 % af 67.800-210.600             121.380
      150 % af 210.600-289.752           118.728  -> 257.058
      CO2 0-117 g á 261 kr                30.537
      CO2 117-150 g á 521 kr              17.193
      CO2 >150 g á 990 kr                 29.700  -> 77.430
      Bundfradrag                        -22.600
      Samlet registreringsafgift         311.888 kr
    """
    beregnet = regime_2021.beregn_afgift(
        afgiftspligtigvaerdi=289_752, reg_date=datetime.date(2023, 7, 1),
        fuel_type="benzin", co2=180)
    _tjek(beregnet, 311_888)


# --- Importelli, 10 regneeksempler med 2026-satser ---------------------------
# Kilde: Importelli, "Registreringsafgift: 10 regneeksempler med 2026-satser",
# opdateret 20. august 2026: https://importelli.dk/registreringsafgift-eksempler/
# Kommerciel kilde (ikke myndighed); eksemplerne er efterregnet i hånden.
# 2026-satser: knæk 76.400 / 237.400 kr, CO2 294/587/1.115 kr/g ved 107/137 g,
# bundfradrag 25.500 kr; el 40 % og 161.300 kr, phev 68 % og 43.000 kr
# (lov nr. 1777 af 29/12 2025); intet batterifradrag i 2026.
D_2026 = datetime.date(2026, 7, 1)


def test_importelli_2026_lille_benzinbil_150000_118g():
    """Importelli 2026, "Lille benzinbil": 150.000 kr, 118 g.

      19.100 + 62.560 = 81.660; CO2 107 x 294 + 11 x 587 = 37.915; -25.500 -> 94.075 kr
    """
    _tjek(regime_2021.beregn_afgift(150_000, D_2026, "benzin", co2=118), 94_075)


def test_importelli_2026_mellemklasse_diesel_200000_128g():
    """Importelli 2026, "Mellemklasse diesel": 200.000 kr, 128 g -> 142.445 kr."""
    _tjek(regime_2021.beregn_afgift(200_000, D_2026, "diesel", co2=128), 142_445)


def test_importelli_2026_stor_benzinbil_250000_145g():
    """Importelli 2026, "Stor benzinbil": 250.000 kr, 145 g -> 207.338 kr."""
    _tjek(regime_2021.beregn_afgift(250_000, D_2026, "benzin", co2=145), 207_338)


def test_importelli_2026_dyr_benzinbil_420000_189g():
    """Importelli 2026, "Dyr benzinbil": 420.000 kr, 189 g -> 511.398 kr."""
    _tjek(regime_2021.beregn_afgift(420_000, D_2026, "benzin", co2=189), 511_398)


def test_importelli_2026_elbil_300000_under_graensen():
    """Importelli 2026, elbil 300.000 kr: under den afgiftsfri grænse (ca. 419.300 kr) -> 0 kr."""
    _tjek(regime_2021.beregn_afgift(300_000, D_2026, "el", co2=0, battery_kwh=60), 0)


def test_importelli_2026_elbil_450000():
    """Importelli 2026, elbil 450.000 kr.

      Skalaafgift 474.850; -25.500 -> 449.350; x 40 % = 179.740; -161.300 -> 18.440 kr
    """
    _tjek(regime_2021.beregn_afgift(450_000, D_2026, "el", co2=0, battery_kwh=60), 18_440)


def test_importelli_2026_elbil_500000():
    """Importelli 2026, elbil 500.000 kr -> 48.440 kr."""
    _tjek(regime_2021.beregn_afgift(500_000, D_2026, "el", co2=0, battery_kwh=60), 48_440)


def test_importelli_2026_plugin_hybrid_350000_25g():
    """Importelli 2026, "Plug-in hybrid": 350.000 kr, 25 g.

      Skalaafgift 324.850; CO2 25 x 294 = 7.350; -25.500 -> 306.700;
      x 68 % = 208.556; -43.000 -> 165.556 kr
    """
    _tjek(regime_2021.beregn_afgift(350_000, D_2026, "phev", co2=25, battery_kwh=12), 165_556)


# =============================================================================
# regime_2017_2020 (3. oktober 2017 - 17. december 2020)
# =============================================================================

def test_jv_2020_benzin_215954_22kml_knaek_2017():
    """Den juridiske vejledning 2020-2, I.A.1.4.2, eksempel "Brugte personbiler", kolonnen for ny bil.

    Kilde: https://tax.dk/jv-2020-2/ia/I_A_1_4_2.htm
    Kilden anvender skalaknækket 185.100 kr (3/10-31/12 2017), ikke 2020-knækket, derfor
    psl20_year=2017. Pris på gaden 388.889 kr inkl. afgift = 215.954 kr + 172.935 kr afgift.
    Benzin, 22 km/l, 6 airbags, 5 NCAP-stjerner, 4 selealarmer (maks. 3 giver fradrag).
      Fradrag i værdi: airbags 5.120 + NCAP 8.000 = 13.120 -> afgiftspligtig værdi 202.834
      85 % af 185.100                    157.335
      150 % af 185.100-202.834            26.600
      Brændstof 22 km/l (2 over 20)       -8.000
      Selealarmer                         -3.000
      Samlet registreringsafgift         172.935 kr
    """
    beregnet = regime_2017_2020.beregn_afgift(
        afgiftspligtigvaerdi=215_954, reg_date=datetime.date(2017, 11, 1), psl20_year=2017,
        fuel_type="benzin", kml=22, airbags=6, ncap_5_stars=True, selealarmer=4)
    _tjek(beregnet, 172_935)


def test_bilpakken_2018_diesel_199001_23kml():
    """Skattestyrelsen, nyhed "Bilpakken er vedtaget" (16. nov. 2017), eksemplet "Ved første registrering".

    Kilde: https://info.skat.dk/data.aspx?oid=2254014
    Diesel, 23 km/l, 6 airbags, maks. NCAP, 3 selealarmer, skalaknæk 189.100 kr (2018-niveau).
      Nypris inkl. registreringsafgift   350.000
      Pris inkl. moms ekskl. afgift      199.001
      Afgiftspligtig værdi               185.881  (= 199.001 - NCAP 8.000 - airbags 5.120)
      Registreringsafgift                150.999 kr
      (= 85 % x 185.881 - 4.000 x (23-22) - 3 x 1.000)
    """
    beregnet = regime_2017_2020.beregn_afgift(
        afgiftspligtigvaerdi=199_001, reg_date=datetime.date(2018, 1, 15),
        fuel_type="diesel", kml=23, airbags=6, ncap_5_stars=True, selealarmer=3)
    _tjek(beregnet, 150_999)


# =============================================================================
# regime_2007_2017 (1. januar 2010 - 2. oktober 2017)
# =============================================================================
# Kendte fejl i regime_2007_2017 (bekræftet af alle tre kilder nedenfor og af
# "Bilpakken"-tabellen, https://info.skat.dk/data.aspx?oid=2254014):
#   - Selealarmfradrag er 200 kr pr. stk. (maks. 3) før 3/10 2017; modellen bruger 1.000 kr.
#   - NCAP-fradraget er 2.000 kr i den afgiftspligtige VÆRDI før 3/10 2017; modellen
#     trækker det fra i afgiften og hæver det til 8.000 kr fra 2016.
FEJL_2007_2017 = (
    "Kendt fejl i regime_2007_2017: selealarmfradrag 1.000 kr (skal være 200 kr pr. stk.) og "
    "NCAP-fradrag trukket fra i afgiften med 8.000 kr fra 2016 (skal være 2.000 kr i den "
    "afgiftspligtige værdi frem til 3/10 2017).")


@pytest.mark.xfail(strict=True, reason=FEJL_2007_2017)
def test_l1_2015_16_benzin_150000_20kml_180pct():
    """Lovforslag L 1 2015-16 (nedsættelse af højeste sats), bemærkningernes eksempel, "Værdiafgift v. 180 pct.".

    Kilde: https://www.retsinformation.dk/api/pdf/175474
    Benzin, pris inkl. moms 150.000 kr, 20 km/l, skalaknæk 82.800 kr (2016-niveau, derfor
    psl20_year=2016), reg. før 20/11 2015 for at ramme 180 pct. Modellen har intet
    radiofradrag, så de 600 kr er trukket fra prisen.
      Fradrag i værdi: radio 600, airbags 4 x 1.280, ABS 3.750, ESP 2.500, NCAP 2.000
      Beskattet værdi                    136.030
      105 % af 82.800                     86.940
      180 % af 82.800-136.030             95.814  -> 182.754
      Energieffektivitet -4.000 x (20-16) -16.000
      Selealarmer (3 stk.)                  -600
      Samlet registreringsafgift         166.354 kr
    """
    beregnet = regime_2007_2017.beregn_afgift(
        pretax_price=150_000 - 600, reg_date=datetime.date(2015, 11, 1), psl20_year=2016,
        fuel_type="benzin", kml=20, airbags=6, abs_brakes=True, esp=True,
        ncap_5_stars=True, selealarmer=3)
    _tjek(beregnet, 166_354)


@pytest.mark.xfail(strict=True, reason=FEJL_2007_2017)
def test_l1_2015_16_benzin_150000_20kml_150pct():
    """Lovforslag L 1 2015-16, samme bil som ovenfor, "Værdiafgift v. 150 pct.".

    Kilde: https://www.retsinformation.dk/api/pdf/175474
      105 % af 82.800                     86.940
      150 % af 82.800-136.030             79.845
      Energieffektivitet                 -16.000
      Selealarmer (3 stk.)                  -600
      Samlet registreringsafgift         150.385 kr
    """
    beregnet = regime_2007_2017.beregn_afgift(
        pretax_price=150_000 - 600, reg_date=datetime.date(2016, 6, 1),
        fuel_type="benzin", kml=20, airbags=6, abs_brakes=True, esp=True,
        ncap_5_stars=True, selealarmer=3)
    _tjek(beregnet, 150_385)


@pytest.mark.xfail(strict=True, reason=FEJL_2007_2017)
def test_jv_2017_2_benzin_146398_18kml():
    """Den juridiske vejledning 2017-2, E.A.8.1.4.2, eksempel "Brugte personbiler", kolonnen for ny bil.

    Kilde: https://www.tax.dk/jv-2017-2/ea/E_A_8_1_4_2.htm
    Skalaknæk 106.600 kr (forhøjet ved FL17), reg. 2017 før 3/10. Pris på gaden 289.370 kr
    inkl. afgift = 146.398 kr + 142.972 kr afgift. Benzin 18 km/l (kildens rækketekst siger
    "over 18,0", men benzingrænsen er 16 km/l; fradraget 8.000 kr = 2 km/l over 16).
      Fradrag i værdi: airbags 5.120, ABS 3.750, ESP 2.500, NCAP 2.000 = 13.370 -> 133.028
      105 % af 106.600                   111.930
      150 % af 106.600-133.028            39.642
      Brændstof                           -8.000
      Selealarmer (4 stk., maks. 3)         -600
      Samlet registreringsafgift         142.972 kr
    """
    beregnet = regime_2007_2017.beregn_afgift(
        pretax_price=146_398, reg_date=datetime.date(2017, 6, 1),
        fuel_type="benzin", kml=18, airbags=6, abs_brakes=True, esp=True,
        ncap_5_stars=True, selealarmer=4)
    _tjek(beregnet, 142_972)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
