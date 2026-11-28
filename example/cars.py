"""
Eksempeldata: en diesel-, en el-, en benzin- og en plugin-hybridbil (phev),
registreret på tre forskellige datoer.

Hver række i DataFrame'en fra lav_biler() er én konkret bil: registreringsdato,
drivmiddel, pris og de egenskaber, afgifterne afhænger af. Hvilke egenskaber
der kræves afhænger af regimet:

    Registreringsafgift (registreringsdato):
      2010-01-01 - 2017-10-02  kml, airbags, abs_brakes, esp, ncap_5_stars, selealarmer
                               (+ battery_kwh for el)
      2017-10-03 - 2020-12-17  kml, airbags, ncap_5_stars, selealarmer
                               (+ battery_kwh for el/phev)
      fra 2020-12-18           co2 (+ battery_kwh for el/phev)

    Periodisk afgift (registreringsdato):
      før 2021-07-01           kml
      fra 2021-07-01           co2

kml er NEDC km/l (for elbiler den benzinækvivalente km/l), co2 er WLTP g/km.
Egenskaber, som et regime ikke bruger, ignoreres, så en bil kan godt have både
kml og co2 udfyldt. Brug NaN/None for egenskaber, der ikke findes (fx battery_kwh
for en dieselbil) — kræver regimet dem, fejler beregningen.
"""
import pandas as pd

EGENSKABER = ["co2", "kml", "battery_kwh", "airbags", "abs_brakes", "esp",
              "ncap_5_stars", "selealarmer"]

SIKKERHED = dict(airbags=6, abs_brakes=True, esp=True, ncap_5_stars=True, selealarmer=3)

DIESEL = dict(fuel_type="diesel", pretax_price=350_000, kml=21.0, co2=125.0,
              battery_kwh=None, **SIKKERHED)
EL = dict(fuel_type="el", pretax_price=350_000, kml=60.0, co2=0.0,
          battery_kwh=60.0, **SIKKERHED)
BENZIN = dict(fuel_type="benzin", pretax_price=250_000, kml=19.0, co2=120.0,
              battery_kwh=None, **SIKKERHED)
# Plugin-hybrid: kml er den blandede NEDC-værdi (el + benzin); co2 < 50 g/km
# giver lavemissionsindfasning fra 2020-12-18.
PHEV = dict(fuel_type="phev", pretax_price=400_000, kml=50.0, co2=30.0,
            battery_kwh=12.0, **SIKKERHED)

REGISTRERINGSDATOER = ("2015-09-01", "2019-09-01", "2025-09-01")


def lav_biler(datoer=REGISTRERINGSDATOER, biler=(DIESEL, EL, BENZIN, PHEV)) -> pd.DataFrame:
    """Én række pr. kombination af registreringsdato og bil."""
    return pd.DataFrame([
        dict(navn=f"{bil['fuel_type']} {dato[:4]}", registration_date=dato, **bil)
        for dato in datoer
        for bil in biler
    ])
