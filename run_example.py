"""
Eksempel: registreringsafgift og periodisk afgift (brændstofforbrugsafgift) for
bilerne i example/cars.py.

Kør fra danish_car_tax_calculators/:  python run_example.py

Beregningen er strict: der bruges ingen TRAIT_DEFAULTS, og manglende eller
ugyldige egenskaber giver en fejl i stedet for et gæt. Se example/cars.py for,
hvilke egenskaber hvert regime kræver.

Kolonnenavnene er de samme som funktionernes argumenter, så hver række sendes
direkte ind som **kwargs. NaN droppes først, så en manglende egenskab bliver til
argumentets None-default, som beregningen afviser.
"""
import pandas as pd

from calculators.periodiske_afgifter.periodiske_afgifter import udregn_periodisk_afgift
from calculators.registreringsafgift.registreringsafgift import udregn_registreringsafgift_strict
from example.cars import lav_biler

# Konstruerer data 
biler = lav_biler()
breakpoint()

# Udregner registreringafgift: 
registreringsafgift_kolonner = ['pretax_price', 'registration_date', 'fuel_type','abs_brakes', 'airbags', 'battery_kwh', 'co2', 'esp', 'kml', 'ncap_5_stars', 'selealarmer']
biler["registreringsafgift"] = biler[registreringsafgift_kolonner].apply(
    lambda bil: udregn_registreringsafgift_strict(**bil.dropna()), axis=1
)

# Udregner nypris 
biler["nypris"] = biler["pretax_price"] + biler["registreringsafgift"]

# Periodisk afgift (kr/år) efter loven på registreringsdatoen, for registreringsåret
periodisk_afgift_kolonner = ["fuel_type", "registration_date", "kml", "co2"]
biler["periodisk_afgift_reg_aar"] = biler[periodisk_afgift_kolonner].apply(
    lambda bil: udregn_periodisk_afgift(t=bil["registration_date"], f=bil["registration_date"],
                                        per_year=2, **bil.dropna()),
    axis=1
)


