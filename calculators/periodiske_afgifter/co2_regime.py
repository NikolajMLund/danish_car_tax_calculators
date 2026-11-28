""""
Nedenstående satser følger lovgivningen (og dens tilpasninger) i Brændstofforbrugsafgiftsloven.
Som den fremgår af Retsinformation.dk

Følgende fil beskriver co2-regimet som er gældende for biler der er indregistreret den 1. juli 2021 eller senere

Generelt om lovtekster:
På retsinformation.dk offentliggøres der løbende LBK'er som beskriver en lovtekst i sin fulde ordlyd. 
Dette er som sådan ikke lovgivningen men snarere opsamlinger af loven så man kan samle sig et overblik over loven.
Man kan tænkte det som et form for checkpoint. selve lovgivningen som den lovgives er snarere ændringerne til en given lov.
Man kan tænke det som de delta changes ml. commits hvis man benytter sig af git meget. 

I det nedenstående er lovgivningen opdelt efter LOV og LBK'er i et forsøg på at vurdere hvilke ændringer der faktisk er foretaget om nogen.
"""
from datetime import date

from .tools import (afrund10, active, lookup_row, regulering, table_starts,
                   table_years, max_reguleringsaar, break_dates,
                   plot_udvikling, plot_over_tid, valider_fuel_type, valider_maal)

# initializing objects 
C = []
reguleringstabel_co2afgift = []
reguleringstabel_dieseludligning = []

registration_periode = ("2021-07-01", None)  # biler indregistreret 1. juli 2021 eller senere


#LBK nr 1147 af 31/05/2021

C.append([('2021-07-01','2025-01-01'), [  # g/km, afgift, diesel-udligning  (pr. halvår)
    (645, 11_680, 6_530),
    (605, 11_050, 6_240),
    (581, 10_440, 5_880),
    (548,  9_830, 5_600),
    (519,  9_220, 5_290),
    (492,  8_580, 5_020),
    (461,  7_970, 4_770),
    (433,  7_360, 4_440),
    (409,  6_730, 4_180),
    (377,  6_120, 3_950),
    (350,  5_510, 3_630),
    (319,  4_900, 3_370),
    (290,  4_260, 3_110),
    (277,  3_660, 2_810),
    (262,  3_350, 2_680),
    (246,  3_040, 2_560),
    (232,  2_730, 2_400),
    (218,  2_430, 2_260),
    (203,  2_120, 2_100),
    (189,  1_820, 1_960),
    (174,  1_510, 1_820),
    (160,  1_190, 1_690),
    (145,    890, 1_570),
    (131,    580, 1_420),
    (116,    540, 1_320),
    (102,    500,   740),
    ( 87,    460,   160),
    ( 80,    430,   160),
    ( 73,    410,   160),
    ( 65,    390,   160),
    ( 58,    370,   160),
    (  0,    330,   160),
]]
)

""" Stk. 3. 
For kalenderåret 2022 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 3,0 pct. 
For kalenderåret 2023 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 9,7 pct. 
For kalenderåret 2024 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 16,8 pct. 
For kalenderåret 2025 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 24,4 pct. 
For kalenderåret 2026 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 36,9 pct. 
De beløb, der fremkommer ved procentreguleringerne efter 1-5. pkt., afrundes opad til nærmeste hele kronebeløb, 
der er deleligt med ti. 
De således forhøjede beløb for CO2-baseret afgift i stk. 1 under A opkræves for det enkelte køretøj fra og med den første afgiftsperiode,
der påbegyndes efter forhøjelsen.
"""

reguleringstabel_co2afgift.append([('2021-07-01', '2025-01-01'), {
  '2021': 1.000,
  '2022': 1.030,
  '2023': 1.097,
  '2024': 1.168,
  '2025': 1.244,
  '2026': 1.369,
}])

reguleringstabel_dieseludligning.append([('2021-07-01', '2025-01-01'), {
  '2021': 1.000,
  '2022': 1.000,
  '2023': 1.000,
  '2024': 1.000,
  '2025': 1.000,
  '2026': 1.000,
}])

#LBK nr 1050 af 12/08/2025: 
# Følgende love blev indført op til denne LBK (altså imellem denne og ovenstående)
# LOV nr 753 af 13/06/2023:  https://www.retsinformation.dk/eli/lta/2023/753
  ### Ikke relevant
# LOV nr 1796 af 28/12/2023: https://www.retsinformation.dk/eli/lta/2023/1796
  ### Beskrivelse af hvad man skal gøre hvis der ikke foreligger en CO2 udledning for varebiler over 2585 kg.
  ### Teknikaliteter omkring hvordan man beregner brændstofforbrug For diesel- og benzindrevne biler med en køreklar vægt på over 2.585 kg
  ### For biler som ikke har oplyst Co2 udledning (relevant for denne lovgivning) ændres en faktor der omregnes med fra 29 til 36.2 for benzinbiler og fra 32 til 40 for dieselbiler 
# LOV nr 1489 af 10/12/2024: https://www.retsinformation.dk/eli/lta/2024/1489
  ### Træder i kraft d. 1. januar 2025
  ### Indfører de nedenstående ændringer og reguleringer.
# LOV nr 1694 af 30/12/2024: https://www.retsinformation.dk/eli/lta/2024/1694
  ### Ikke relevant ændringer som ændrer på bagatelgrænser i opkrævningen.
# LOV nr 563 af 27/05/2025:  https://www.retsinformation.dk/eli/lta/2025/563
  ### Opregulering af CO2-afgiften i nedenstående tabel indføres her.
  ### BEMÆRKNING: Denne her justering medførte en tibagebetaling jf. https://motorst.dk/nyheder/presse-og-nyheder/aendrede-regler-i-lovgivningen-for-periodisk-afgift



C.append([('2025-01-01', None), [ 
  #g/km, afgift, dieseuludligningafgift
    (645, 13_650, 6_530),
    (605, 12_910, 6_240),
    (581, 12_200, 5_880),
    (548, 11_490, 5_600),
    (519, 10_770, 5_290),
    (492, 10_030, 5_020),
    (461,  9_310, 4_770),
    (433,  8_600, 4_440),
    (409,  7_870, 4_180),
    (377,  7_150, 3_950),
    (350,  6_440, 3_630),
    (319,  5_730, 3_370),
    (290,  4_980, 3_110),
    (277,  4_280, 2_810),
    (262,  3_920, 2_680),
    (246,  3_560, 2_560),
    (232,  3_190, 2_400),
    (218,  2_840, 2_260),
    (203,  2_480, 2_100),
    (189,  2_130, 1_960),
    (174,  1_770, 1_820),
    (160,  1_390, 1_690),
    (145,  1_040, 1_570),
    (131,    680, 1_420),
    (116,    640, 1_320),
    (102,    590,   740),
    ( 87,    540,   160),
    ( 80,    510,   160),
    ( 73,    480,   160),
    ( 65,    460,   160),
    ( 58,    440,   160),
    (  0,    390,   160),
]])


""" Dokumentation for nedenstående tabel: paragraf 3 c. Gældende fra 
 Stk. 3. For kalenderåret 2025 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 6,5 pct. 
 Fra og med kalenderåret 2026 forhøjes de i stk. 1 under A angivne beløb for CO2-baseret afgift med 17,2 pct. 
 De beløb, der fremkommer ved procentreguleringerne efter 1. og 2. pkt., afrundes opad til nærmeste hele kronebeløb, 
 der er deleligt med ti. 
 De således forhøjede beløb for CO2-baseret afgift i stk. 1 under A opkræves for det enkelte køretøj fra og med den første afgiftsperiode, 
 der påbegyndes efter forhøjelsen.
 """

# Teknisk set er det fra d. 2025-05-27, men jf.  https://motorst.dk/nyheder/presse-og-nyheder/aendrede-regler-i-lovgivningen-for-periodisk-afgift
# ser det ud som om det skal tolkes som en fejl og afgiftsforskellene er efterfølgende blevet refunderet.
# Så jeg sætter dem til 2025-01-01.
reguleringstabel_co2afgift.append([('2025-01-01',None), {
  '2024': 1.000, 
  '2025': 1.065, # +6.5 pct
  '2026': 1.172, # +17.2 pct  
}])
"""
 Stk. 4. For kalenderårene 2025 og 2026 nedsættes de i stk. 1 angivne beløb for udligningsafgift med 30 pct. 
 Fra og med kalenderåret 2027 nedsættes de i stk. 1 angivne beløb for udligningsafgift med 21 pct. 
 De beløb, der fremkommer ved procentreguleringerne efter 1. og 2. pkt., 
 afrundes opad til nærmeste hele kronebeløb, der er deleligt med ti. 
 De således nedsatte beløb for udligningsafgift i stk. 1 opkræves for det enkelte køretøj fra og med den første afgiftsperiode, 
 der påbegyndes efter nedsættelsen.
"""

reguleringstabel_dieseludligning.append([('2025-01-01', None),{
  '2024': 1.000,
  '2025': 0.700,
  '2026': 0.700,
  '2027': 0.790,
}])

# ---------------------------------------------------------------------------
# Opslagsfunktioner
#
# Selve opslagsmaskineriet ligger i tools.py, som deles med km/l-regimerne.
# Se dér for en beskrivelse af den bitemporale (t, f)-struktur.
# ---------------------------------------------------------------------------


def co2_periodisk_afgift(fuel_type, co2, t, f, round_fn=afrund10, per_year=1):
    """Halvårlig brændstofforbrugsafgift (CO2-regimet) for et køretøj.

    Gælder biler indregistreret i registration_periode (1. juli 2021 eller
    senere). Afgiften slås op langs to tidsmargener:

    fuel_type: 'benzin', 'diesel', 'el' eller 'phev'. Kun diesel betaler
               udligningsafgift; øvrige betaler kun CO2-afgift.
    co2:       WLTP CO2-udslip i g/km.
    t:         datostreng — hvilken lovgivning der var gældende.
    f:         datostreng — hvis kalenderår afgiften beregnes for, som loven
               var tiltænkt på tidspunkt t.
    round_fn:  afrundingsfunktion (default afrund10, lovgivningens afrunding).
    per_year:  1 = halvårlig afgift (default), 2 = årlig afgift.

    Returnerer samlet afgift i kr.
    """
    t_date = date.fromisoformat(t)
    year = date.fromisoformat(f).year
    fuel = valider_fuel_type(fuel_type)
    valider_maal("co2", co2)

    rows = active(C, t_date)
    _, co2_sats, udligning_sats = lookup_row(rows, co2)

    co2_afgift = round_fn(co2_sats * regulering(reguleringstabel_co2afgift, t_date, year))

    if fuel == "diesel":
        udligning = round_fn(udligning_sats * regulering(reguleringstabel_dieseludligning, t_date, year))
    else:
        udligning = 0

    return (co2_afgift + udligning) * per_year


def plot_afgift_udvikling(fuel_type, co2, t, fig=None, per_year=1, **layout_kwargs):
    """Plot hvordan den periodiske afgift for en specifik bil er tiltænkt at
    udvikle sig hen over kalenderåret f, som loven stod på tidspunkt t.

    fuel_type:     'benzin', 'diesel', 'el' eller 'phev'.
    co2:           WLTP CO2-udslip i g/km (definerer bilen sammen med fuel_type).
    t:             datostreng ELLER liste af datostrenge — én linje pr. t
                   (viser hvordan den tiltænkte fremtidige bane flytter sig når
                   lovgivningen ændres).
    fig:           eksisterende plotly-figur der tilføjes til; oprettes hvis None.
    per_year:      1 = kr/halvår (default), 2 = kr/år.
    layout_kwargs: sendes videre til fig.update_layout(...) (fx template,
                   width, height, font) så figuren kan tilpasses render-setup.

    Returnerer plotly-figuren (kald fig.show() for at vise den).
    """
    ts = [t] if isinstance(t, str) else list(t)

    # Fælles x-akse: foreningsmængden af kalenderår i de gældende CO2-reguleringstabeller.
    years = table_years(reguleringstabel_co2afgift, ts)

    return plot_udvikling(
        lambda ti, fi: co2_periodisk_afgift(fuel_type, co2, ti, fi, per_year=per_year),
        ts, years,
        titel=f"Periodisk afgift – {fuel_type}, {co2} g CO₂/km",
        y_titel="Afgift (kr/år)" if per_year == 2 else "Afgift (kr/halvår)",
        fig=fig, **layout_kwargs,
    )


def plot_afgift_over_tid(fuel_type, co2, start=None, end=None, fig=None, per_year=1, **layout_kwargs):
    """Plot den faktisk gældende periodiske afgift, som den udvikler sig over
    kalendertid: for hver dato d beregnes afgiften med t = f = d.

    Dvs. den til enhver tid gældende lovgivning (t) anvendt på det aktuelle
    kalenderår (f) — modsat plot_afgift_udvikling der fastholder t og varierer f.

    fuel_type:     'benzin', 'diesel', 'el' eller 'phev'.
    co2:           WLTP CO2-udslip i g/km.
    start / end:   datostrenge for tidsvinduet; default = tidligste
                   ikrafttrædelsesdato hhv. 31. dec i seneste reguleringsår.
    fig:           eksisterende plotly-figur; oprettes hvis None.
    per_year:      1 = kr/halvår (default), 2 = kr/år.
    layout_kwargs: sendes videre til fig.update_layout(...).

    Returnerer plotly-figuren (kald fig.show() for at vise den).
    """
    starts = table_starts(C, reguleringstabel_co2afgift, reguleringstabel_dieseludligning)
    lo = date.fromisoformat(start) if start else min(starts)
    if end:
        hi = date.fromisoformat(end)
    else:
        hi = date(max_reguleringsaar(reguleringstabel_co2afgift,
                                     reguleringstabel_dieseludligning), 12, 31)

    return plot_over_tid(
        lambda ti, fi: co2_periodisk_afgift(fuel_type, co2, ti, fi, per_year=per_year),
        break_dates(starts, lo, hi),
        navn=f"{fuel_type}, {co2} g/km",
        titel=f"Faktisk gældende periodisk afgift over tid (t = f) – {fuel_type}, {co2} g CO₂/km",
        y_titel="Afgift (kr/år)" if per_year == 2 else "Afgift (kr/halvår)",
        fig=fig, **layout_kwargs,
    )


if __name__ == "__main__":
    # Demo: den tiltænkte udvikling for en benzinbil (250 g/km) set fra
    # to forskellige lovgivningstidspunkter (før/efter 2025-05-27).
    plot_afgift_udvikling("Benzin", 70, t=["2021-07-01", '2025-01-01', "2025-05-27"]).show()

    # Demo: den faktisk gældende afgift over tid (t = f) for samme bil.
    plot_afgift_over_tid("Benzin", 400).show()

