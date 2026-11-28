""""
Nedenstående satser følger lovgivningen (og dens tilpasninger) i Brændstofforbrugsafgiftsloven.
Som den fremgår af Retsinformation.dk

Følgende fil beskriver km/l-regimet som er gældende for biler der er indregistreret imellem d. 01. juli 2017 og 1. juli 2021.

Generelt om lovtekster:
På retsinformation.dk offentliggøres der løbende LBK'er som beskriver en lovtekst i sin fulde ordlyd. 
Dette er som sådan ikke lovgivningen men snarere opsamlinger af loven så man kan samle sig et overblik over loven.
Man kan tænkte det som et form for checkpoint. Selve lovgivningen som den lovgives er snarere ændringerne til en given lov.
Man kan tænke det som de delta changes ml. commits hvis man benytter sig af git meget. 

I det nedenstående er lovgivningen opdelt efter LOV og LBK'er i et forsøg på at vurdere hvilke ændringer der faktisk er foretaget om nogen.
"""

from datetime import date

from .tools import (afrund10, near10, active, lookup_row, regulering, table_starts,
                   table_years, max_reguleringsaar, break_dates,
                   plot_udvikling, plot_over_tid, valider_fuel_type, valider_maal)

# initializing objects 
A_person = []
B_person = []

A_vare = []
B_vare = [] 

reguleringstabel_forbrugsafgift = []
reguleringstabel_dieseludligning = []

brintbil_afgiftsfritagelse = []
elbil_afgiftsfritagelse = []

registration_periode = ('2017-10-03', '2021-07-01')  # biler indregistreret mellem d. 3. oktober 2017 og frem til d. 1. juli 2021

#Starter ved LBK nr 835 af 01/07/2011

# First entry documetns the 
elbil_afgiftsfritagelse.append([(None, '2012-01-01'),(None, '2012-12-31')])
brintbil_afgiftsfritagelse.append([(None, '2012-01-01'),(None, '2012-12-31')])

# LOV nr 1384 af 28/12/2011
# (satserne er forhøjet ift. LBK nr 835 ovenfor)


## LOV nr 924 af 18/09/2012: https://www.retsinformation.dk/eli/lta/2012/924
  ### Ændring af satser og afgiftsfritagelse for elbiler forlænget.
  ### Denne lov trådte i kraft d. 18-09-2012, men sætter afgiftniveauet frem til efter 2015-01-01.

# (Forbrugsafgift uændret ift. LOV 1384; udligningen ændres og
#  er årsopdelt for 2013 og 2014, derfor to B-entries.)

# LOV nr 1353 af 21/12/2012: https://www.retsinformation.dk/eli/lta/2012/1353
 ### dieseludligningen reguleres med nettoprisindekset i perioden 2016-2020 med nettoprisindeksets årsgennemsnit i året 2 år forud for det kalenderår, i hvilket satsen skal gælde.
 ### i 2018 forhøjes A og B tabellen med 5,5 pct. (forbrugsafgift), 
 ### Træder i kraft d. 1. januar 2013.

A_person.append([('2015-01-01', '2018-07-01'), [
    (20.0,    310),
    (18.2,    600),
    (16.7,    890),
    (15.4,   1190),
    (14.3,   1480),
    (13.3,   1770),
    (12.5,   2060),
    (11.8,   2350),
    (11.1,   2640),
    (10.5,   2930),
    (10.0,   3230),
    ( 9.1,   3800),
    ( 8.3,   4400),
    ( 7.7,   4980),
    ( 7.1,   5560),
    ( 6.7,   6140),
    ( 6.3,   6730),
    ( 5.9,   7310),
    ( 5.6,   7890),
    ( 5.3,   8500),
    ( 5.0,   9080),
    ( 4.8,   9650),
    ( 4.5,  10230),
    ( 0.0,  10830),
]])
A_vare.append(A_person[-1].copy()) #Ovenstående gælder også for varebiler


# B – Dieseldrevne biler:  (nedre km/l-grænse, forbrugsafgift, udligningsafgift)
B_person.append([('2015-01-01', '2018-09-13'), [
    (32.1,      0,    120),  # '-' i loven -> 0
    (28.1,      0,    580),  # '-' i loven -> 0
    (25.0,      0,   1040),  # '-' i loven -> 0
    (22.5,    310,   1130),
    (20.5,    600,   1240),
    (18.8,    890,   1340),
    (17.3,   1190,   1450),
    (16.1,   1480,   1550),
    (15.0,   1770,   1670),
    (14.1,   2060,   1790),
    (13.2,   2350,   1910),
    (12.5,   2640,   2030),
    (11.9,   2930,   2130),
    (11.3,   3230,   2230),
    (10.2,   3800,   2470),
    ( 9.4,   4400,   2680),
    ( 8.7,   4980,   2890),
    ( 8.1,   5560,   3140),
    ( 7.5,   6140,   3320),
    ( 7.0,   6730,   3530),
    ( 6.6,   7310,   3790),
    ( 6.2,   7890,   3990),  # BEMÆRK: kilden siger 8.890, rettes senere i næste gennemgang af loven.
    ( 5.9,   8500,   4200),
    ( 5.6,   9080,   4450),
    ( 5.4,   9650,   4670),
    ( 5.1,  10230,   4960),
    ( 0.0,  10830,   5190),
]])
B_vare.append(B_person[-1].copy()) #Ovenstående gælder også for varebiler

""" Paragraf 8 ændrer lovens paragraf 3 med følgende ordlyd:
Stk. 6. Fra og med kalenderåret 2016 og til og med kalenderåret 2020 reguleres de i stk. 1 under B angivne beløb for udligningsafgift på grundlag af nettoprisindeksets årsgennemsnit i året 2 år forud for det kalenderår, 
i hvilket satsen skal gælde. Beløbene forhøjes eller nedsættes med samme procent som den, 
hvormed nettoprisindekset er ændret i forhold til niveauet i 2013. Den procentvise ændring beregnes med én decimal. 
De beløb, der fremkommer efter procentreguleringen, afrundes opad til nærmeste hele kronebeløb, der er deleligt med ti.
Stk. 7. For kalenderåret 2018 forhøjes de i stk. 1 under A og B angivne beløb for forbrugsafgift med 5,5 pct. De beløb, 
der fremkommer efter procentforhøjelsen, afrundes opad til nærmeste hele kronebeløb, der er deleligt med ti. 
De således forhøjede beløb gælder for forbrugsafgift, der opkræves i kalenderåret 2018 til og med kalenderåret 2020.
Stk. 8. Reguleringer efter stk. 5 og den i stk. 6 fastsatte forhøjelse har virkning for det enkelte køretøj fra og med den første afgiftsperiode, 
der begynder den 1. januar eller senere i kalenderåret.
"""

reguleringstabel_forbrugsafgift.append([('2016-01-01', '2021-01-01'), {
   '2016': 1.000,
   '2017': 1.000,
   '2018': 1.055,
   '2019': 1.055,
   '2020': 1.055,
   }])

# Nettoprisindekset  for perioden 2010-2025 (kilde: Danmarks Statistik, nettoprisindeks, årsgennemsnit)
#2010	   2011	   2012	2013	2014	2015	2016	2017	2018	2019	2020	2021	2022	2023	2024	2025
#77.05	79.03	   80.5	81.21	81.81	82.35	82.74	83.78	84.48	85.23	85.52	86.79	93.49	97.2	98.11	100

reguleringstabel_dieseludligning.append([('2016-01-01', '2021-01-01'), {
   '2016': 81.81/81.21, # 2014/2013
   '2017': 82.35/81.21, # 2015/2013
   '2018': 82.74/81.21, # 2016/2013
   '2019': 83.78/81.21, # 2017/2013
   '2020': 84.48/81.21, # 2018/2013
   }])

# Der er lovændringer op til næste LBK: 
# LOV nr 1503 af 23/12/2014: https://www.retsinformation.dk/eli/lta/2014/1503
 ### For dieseldrevne biler med tilladelse til erhvervsmæssig persontransport betales dobbelt udligningsafgift.
# LOV nr 1532 af 27/12/2014: https://www.retsinformation.dk/eli/lta/2014/1532
 ### Virker ikke relevant. 
# LOV nr 1889 af 29/12/2015: https://www.retsinformation.dk/eli/lta/2015/1889
 ### Elbilers fritagelse udgår.
 ### udvidelse af afgiftsfritagelsen for brintbiler...
 ### Ændrer omregningsmetoden fra Wh/km til km/l for elbiler og hvis det ikke findes en andel af bilens vægt.
# LOV nr 650 af 08/06/2016:  https://www.retsinformation.dk/eli/lta/2016/650
 ### Tilføjer metoder til udregne forbrugsafgift i nogle edge cases.


# LOV nr 687 af 08/06/2017:  https://www.retsinformation.dk/eli/lta/2017/687
 ### udvider afgiftsfritagelsen for elbiler til 2020-12-31.
 ### Ændringer i udregningen af nogle teknikaliteter ift. km/l for gas biler. 
 ### 

brintbil_afgiftsfritagelse.append([('2017-07-01', '2019-01-01'), (None, '2020-12-31')])


# ER NÅET TIL LBK nr 1031 af 23/08/2017: https://www.retsinformation.dk/eli/lta/2017/1031
#@NikolajMollLund NÅET HER TIL!!!

# LOV nr 1195 af 14/11/2017: https://www.retsinformation.dk/eli/lta/2017/1195
#  Stk. 3. § 2 træder i kraft den 1. juli 2018 og har virkning for køretøjer, 
#  som er registreret første gang i Danmark den 3. oktober 2017 eller senere.
# KOMMENTAR: Der er nu to datoer i spil. 
# Loven gælder for biler registreret første gang i 3. oktober 2017 eller senere
# Træder i kraft d. 1. juli 2018

A_person.append([('2018-07-01', '2018-09-13'), [
    (50.0,    310),
    (44.4,    350),
    (40.0,    365),
    (36.4,    380),
    (33.3,    400),
    (28.6,    430),
    (25.0,    470),
    (22.2,    510),
    (20.0,    545),
    (18.2,    840),
    (16.7,   1120),
    (15.4,   1430),
    (14.3,   1720),
    (13.3,   2005),
    (12.5,   2300),
    (11.8,   2580),
    (11.1,   2880),
    (10.5,   3170),
    (10.0,   3460),
    ( 9.1,   4030),
    ( 8.3,   4640),
    ( 7.7,   5220),
    ( 7.1,   5800),
    ( 6.7,   6370),
    ( 6.3,   6970),
    ( 5.9,   7550),
    ( 5.6,   8130),
    ( 5.3,   8730),
    ( 5.0,   9310),
    ( 4.8,   9890),
    ( 4.5,  10470),
    ( 0.0,  11070),
]])

# leaving this as it might be relevant later. 
A_vare.append([('2018-07-01', '2018-09-13'), [
    (20.0,    310),
    (18.2,    600),
    (16.7,    890),
    (15.4,   1190),
    (14.3,   1480),
    (13.3,   1770),
    (12.5,   2060),
    (11.8,   2350),
    (11.1,   2640),
    (10.5,   2930),
    (10.0,   3230),
    ( 9.1,   3800),
    ( 8.3,   4400),
    ( 7.7,   4980),
    ( 7.1,   5560),
    ( 6.7,   6140),
    ( 6.3,   6730),
    ( 5.9,   7310),
    ( 5.6,   7890),
    ( 5.3,   8500),
    ( 5.0,   9080),
    ( 4.8,   9650),
    ( 4.5,  10230),
    ( 0.0,  10830),
]])

# LOV nr 1431 af 11/12/2017: https://www.retsinformation.dk/eli/lta/2017/1431


# LOV nr 1130 af 11/09/2018: https://www.retsinformation.dk/eli/lta/2017/1431

A_person.append([('2018-09-13', '2021-01-01'), [  # sidste km/l-tabel for efter-kohorten; åben fremad
    (50.0,    310),
    (44.4,    350),
    (40.0,    365),
    (36.4,    380),
    (33.3,    400),
    (28.6,    430),
    (25.0,    470),
    (22.2,    510),
    (20.0,    545),
    (18.2,    840),
    (16.7,   1120),
    (15.4,   1430),
    (14.3,   1720),
    (13.3,   2005),
    (12.5,   2300),
    (11.8,   2580),
    (11.1,   2880),
    (10.5,   3170),
    (10.0,   3460),
    ( 9.1,   4030),
    ( 8.3,   4640),
    ( 7.7,   5220),
    ( 7.1,   5800),
    ( 6.7,   6370),
    ( 6.3,   6970),
    ( 5.9,   7550),
    ( 5.6,   8130),
    ( 5.3,   8730),
    ( 5.0,   9310),
    ( 4.8,   9890),
    ( 4.5,  10470),
    ( 0.0,  11070),
]])

A_vare.append([('2018-09-13', '2021-01-01'), [  # sidste km/l-tabel for efter-kohorten; åben fremad
    (20.0,    310),
    (18.2,    600),
    (16.7,    890),
    (15.4,   1190),
    (14.3,   1480),
    (13.3,   1770),
    (12.5,   2060),
    (11.8,   2350),
    (11.1,   2640),
    (10.5,   2930),
    (10.0,   3230),
    ( 9.1,   3800),
    ( 8.3,   4400),
    ( 7.7,   4980),
    ( 7.1,   5560),
    ( 6.7,   6140),
    ( 6.3,   6730),
    ( 5.9,   7310),
    ( 5.6,   7890),
    ( 5.3,   8500),
    ( 5.0,   9080),
    ( 4.8,   9650),
    ( 4.5,  10230),
    ( 0.0,  10830),
]])

B_person.append([('2018-09-13', '2021-01-01'), [   # sidste km/l-tabel for efter-kohorten; åben fremad
    (56.3,    310,    120),
    (50.0,    350,    120),
    (45.0,    365,    120),
    (41.0,    380,    120),
    (37.6,    400,    120),
    (32.1,    430,    120),
    (28.1,    470,    580),
    (25.0,    510,   1040),
    (22.5,    545,   1130),
    (20.5,    840,   1240),
    (18.8,   1120,   1340),
    (17.3,   1430,   1450),
    (16.1,   1720,   1550),
    (15.0,   2005,   1670),
    (14.1,   2300,   1790),
    (13.2,   2580,   1910),
    (12.5,   2880,   2030),
    (11.9,   3170,   2130),
    (11.3,   3460,   2230),
    (10.2,   4030,   2470),
    ( 9.4,   4640,   2680),
    ( 8.7,   5220,   2890),
    ( 8.1,   5800,   3140),
    ( 7.5,   6370,   3320),
    ( 7.0,   6970,   3530),
    ( 6.6,   7550,   3790),
    ( 6.2,   8130,   3990),
    ( 5.9,   8730,   4200),
    ( 5.6,   9310,   4450),
    ( 5.4,   9890,   4670),
    ( 5.1,  10470,   4960),
    ( 0.0,  11070,   5190),
]])
B_vare.append([('2018-09-13', '2021-01-01'), [   # sidste km/l-tabel for efter-kohorten; åben fremad
    (32.1,      0,    120),  # '–' i loven -> 0
    (28.1,      0,    580),  # '–' i loven -> 0
    (25.0,      0,   1040),  # '–' i loven -> 0
    (22.5,    310,   1130),
    (20.5,    600,   1240),
    (18.8,    890,   1340),
    (17.3,   1190,   1450),
    (16.1,   1480,   1550),
    (15.0,   1770,   1670),
    (14.1,   2060,   1790),
    (13.2,   2350,   1910),
    (12.5,   2640,   2030),
    (11.9,   2930,   2130),
    (11.3,   3230,   2230),
    (10.2,   3800,   2470),
    ( 9.4,   4400,   2680),
    ( 8.7,   4980,   2890),
    ( 8.1,   5560,   3140),
    ( 7.5,   6140,   3320),
    ( 7.0,   6730,   3530),
    ( 6.6,   7310,   3790),
    ( 6.2,   7890,   3990),
    ( 5.9,   8500,   4200),
    ( 5.6,   9080,   4450),
    ( 5.4,   9650,   4670),
    ( 5.1,  10230,   4960),
    ( 0.0,  10830,   5190),
]])


brintbil_afgiftsfritagelse.append([('2019-01-01', None), (None, '2021-12-31')])

#LOV nr 203 af 13/02/2021: https://www.retsinformation.dk/eli/lta/2021/203

A_person.append([('2021-01-01', None), [   # <-- bekræft gyldighedsperiode
    (50.0,    330),
    (44.4,    370),
    (40.0,    390),
    (36.4,    410),
    (33.3,    430),
    (28.6,    460),
    (25.0,    500),
    (22.2,    540),
    (20.0,    580),
    (18.2,    890),
    (16.7,   1190),
    (15.4,   1510),
    (14.3,   1820),
    (13.3,   2120),
    (12.5,   2430),
    (11.8,   2730),
    (11.1,   3040),
    (10.5,   3350),
    (10.0,   3660),
    ( 9.1,   4260),
    ( 8.3,   4900),
    ( 7.7,   5510),
    ( 7.1,   6120),
    ( 6.7,   6730),
    ( 6.3,   7360),
    ( 5.9,   7970),
    ( 5.6,   8580),
    ( 5.3,   9220),
    ( 5.0,   9830),
    ( 4.8,  10440),
    ( 4.5,  11050),
    ( 0.0,  11680),
]])


A_vare.append([('2021-01-01', None), [   # <-- bekræft gyldighedsperiode
    (20.0,    330),
    (18.2,    640),
    (16.7,    940),
    (15.4,   1260),
    (14.3,   1570),
    (13.3,   1870),
    (12.5,   2180),
    (11.8,   2480),
    (11.1,   2790),
    (10.5,   3100),
    (10.0,   3410),
    ( 9.1,   4010),
    ( 8.3,   4650),
    ( 7.7,   5260),
    ( 7.1,   5870),
    ( 6.7,   6480),
    ( 6.3,   7110),
    ( 5.9,   7720),
    ( 5.6,   8330),
    ( 5.3,   8970),
    ( 5.0,   9580),
    ( 4.8,  10190),
    ( 4.5,  10800),
    ( 0.0,  11430),
]])

B_person.append([('2021-01-01', None), [  
    (56.3,    330,    130),
    (50.0,    370,    130),
    (45.0,    390,    130),
    (41.0,    410,    130),
    (37.6,    430,    130),
    (32.1,    460,    130),
    (28.1,    500,    610),
    (25.0,    540,   1090),
    (22.5,    580,   1180),
    (20.5,    890,   1300),
    (18.8,   1190,   1400),
    (17.3,   1510,   1510),
    (16.1,   1820,   1620),
    (15.0,   2120,   1740),
    (14.1,   2430,   1870),
    (13.2,   2730,   1990),
    (12.5,   3040,   2120),
    (11.9,   3350,   2220),
    (11.3,   3660,   2330),
    (10.2,   4260,   2580),
    ( 9.4,   4900,   2790),
    ( 8.7,   5510,   3010),
    ( 8.1,   6120,   3270),
    ( 7.5,   6730,   3460),
    ( 7.0,   7360,   3680),
    ( 6.6,   7970,   3950),
    ( 6.2,   8580,   4160),
    ( 5.9,   9220,   4380),
    ( 5.6,   9830,   4640),
    ( 5.4,  10440,   4870),
    ( 5.1,  11050,   5170),
    ( 0.0,  11680,   5410),
]])

B_vare.append([('2021-01-01', None), [   # <-- bekræft gyldighedsperiode
    (32.1,      0,    130),  # '–' i loven -> 0
    (28.1,      0,    610),  # '–' i loven -> 0
    (25.0,      0,   1090),  # '–' i loven -> 0
    (22.5,    330,   1180),
    (20.5,    640,   1300),
    (18.8,    940,   1400),
    (17.3,   1260,   1510),
    (16.1,   1570,   1620),
    (15.0,   1870,   1740),
    (14.1,   2180,   1870),
    (13.2,   2480,   1990),
    (12.5,   2790,   2120),
    (11.9,   3100,   2220),
    (11.3,   3410,   2330),
    (10.2,   4010,   2580),
    ( 9.4,   4650,   2790),
    ( 8.7,   5260,   3010),
    ( 8.1,   5870,   3270),
    ( 7.5,   6480,   3460),
    ( 7.0,   7110,   3680),
    ( 6.6,   7720,   3950),
    ( 6.2,   8330,   4160),
    ( 5.9,   8970,   4380),
    ( 5.6,   9580,   4640),
    ( 5.4,  10190,   4870),
    ( 5.1,  10800,   5170),
    ( 0.0,  11430,   5410),
]])

# Regulering:
# LOV ... § 9  (§ 3, stk. 11–13):
#   Stk. 11: stk.1-beløbene (A-forbrug, B-forbrug og B-udligning) opkræves fra
#            første afgiftsperiode 2021-01-01 eller senere  ->  basis = faktor 1,000.
#   Stk. 13: forbrugsafgift (A og B) forhøjes pr. kalenderår, relativt til stk.1-basis.
#            Afrundes OPAD (afrund10).
reguleringstabel_forbrugsafgift.append([('2021-01-01', '2025-05-28'), {
  '2021': 1.000,   # stk. 11 (basis)
  '2022': 1.030,   # stk. 13: +3,0 %
  '2023': 1.097,   #          +9,7 %
  '2024': 1.168,   #          +16,8 %
  '2025': 1.244,   #          +24,4 %
  '2026': 1.369,   #          +36,9 %
}])

#   Stk. 12: B-udligning forhøjes 20,7 % pr. 15. februar 2021, relativt til stk.1-basis.
#            Afrundes til NÆRMESTE tier (ikke opad — se note).
#            Springet sker midt i året, så det udtrykkes via to (start, slut)-vinduer,
#            fordi den år-nøglede dict ikke kan skelne før/efter 15. feb inden for 2021.
reguleringstabel_dieseludligning.append([('2021-01-01', '2021-02-15'), {
  '2021': 1.000,   # stk. 11: basis indtil 15. feb 2021
}])

reguleringstabel_dieseludligning.append([('2021-02-15', '2025-01-01'), 
  {'2021': 1.207, '2022': 1.207, '2023': 1.207, '2024': 1.207, '2025': 1.207},   # stk. 12: +20,7 %; føres uændret fremad (stk. 13 rører ikke udligning)
])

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

# samme satser, men bliver nedreguleret. 
reguleringstabel_dieseludligning.append([
    ('2025-01-01', None), 
    {'2021': 1.207, 
     '2022': 1.207, 
     '2023': 1.207, 
     '2024': 1.207, 
     '2025': 1.207*(1-0.3), #nedsaettes med 30 pct. 
     '2026': 1.207*(1-0.3), #nedsaettes med 30 pct.  
     '2027': 1.207*(1-0.21), #nedsaettes med 21 pct.
    } 
])


# LOV nr 1694 af 30/12/2024: https://www.retsinformation.dk/eli/lta/2024/1694
  ### Ikke relevant ændringer som ændrer på bagatelgrænser i opkrævningen.
# LOV nr 563 af 27/05/2025:  https://www.retsinformation.dk/eli/lta/2025/563
  ### BEMÆRKNING: Denne her justering medførte en tibagebetaling jf. https://motorst.dk/nyheder/presse-og-nyheder/aendrede-regler-i-lovgivningen-for-periodisk-afgift

reguleringstabel_forbrugsafgift.append([
    ('2025-05-28', None),
    {
        '2025': 1.065*1.168, # 1.168 tager den originale tabel frem til den som er referencetabellen i LOV nr 563 af 27/05/2025.
        '2026': 1.172*1.168, 
    }
])

# ---------------------------------------------------------------------------
# Opslagsfunktioner
#
# Selve opslagsmaskineriet ligger i tools.py, som deles med de øvrige regimer.
# Se dér for en beskrivelse af den bitemporale (t, f)-struktur.
# ---------------------------------------------------------------------------

# Udligningsafgiftens afrunding er tidsafhængig:
#   stk. 6  (nettoprisindeks 2016-2020):      afrundes OPAD
#   stk. 12 (+20,7 pct. fra 2021-02-15):      afrundes til NÆRMESTE tier
# Forskellen er reel: 1180 x 1,207 = 1424,26 giver 1420 med near10 (som den
# offentliggjorte 2024-tabel) men 1430 med afrund10.
_STK12_FRA = date(2021, 2, 15)


def _afrunding_udligning(t_date):
    """Afrundingsregel for udligningsafgiften på tidspunkt t."""
    return near10 if t_date >= _STK12_FRA else afrund10


def _dato(d):
    """Datostreng -> date. None betyder åben grænse og bevares som None."""
    return date.fromisoformat(d) if d else None


def _regulering(reg_entries, t_date, year):
    """Som tools.regulering, men falder tilbage på faktor 1,0 hvis ingen
    reguleringstabel var i kraft på t. Reguleringstabellerne starter først
    2016-01-01, mens satstabellerne starter 2015-01-01 — i det vindue var der
    ingen regulering lovgivet, og stk.1-beløbene gælder derfor uændret."""
    try:
        return regulering(reg_entries, t_date, year)
    except ValueError:
        return 1.0


def _fritaget(entries, t_date, year):
    """Er en bil af den pågældende type fritaget for afgift i kalenderåret?

    Fritagelsesvinduerne har form [(start, slut), (fritaget_fra, fritaget_til)].
    Bemærk asymmetrien: det ydre (start, slut) angiver hvornår reglen var
    gældende lovgivning og har eksklusiv slut som alt andet, mens payloadens
    slutdato er INKLUSIV — loven siger 'til og med' (fx '2021-12-31' betyder at
    hele kalenderåret 2021 er fritaget). None betyder åben i begge ender.
    Ingen gældende regel på t -> ikke fritaget."""
    for (start, slut), (frit_fra, frit_til) in entries:
        lo, hi = _dato(start), _dato(slut)
        if (lo is None or lo <= t_date) and (hi is None or t_date < hi):
            fra, til = _dato(frit_fra), _dato(frit_til)
            return ((fra is None or year >= fra.year)
                    and (til is None or year <= til.year))
    return False


def kml_periodisk_afgift(fuel_type, kml, t, f, koretoj="person", per_year=1):
    """Halvårlig brændstofforbrugsafgift (km/l-regimet) for et køretøj.

    Gælder biler indregistreret i registration_periode (3. oktober 2017 til og
    med 30. juni 2021). Afgiften slås op langs to tidsmargener:

    fuel_type: 'benzin', 'diesel', 'el', 'phev' eller 'brint'. Kun diesel betaler
               udligningsafgift; øvrige betaler kun forbrugsafgift. El- og
               brintbiler kan være helt fritaget, jf. fritagelsestabellerne.
    kml:       brændstofforbrug i km/liter.
    t:         datostreng — hvilken lovgivning der var gældende.
    f:         datostreng — hvis kalenderår afgiften beregnes for, som loven
               var tiltænkt på tidspunkt t.
    koretoj:   'person' (default) eller 'vare'. Fra 2018-07-01 har person- og
               varebiler hver sin satstabel.
    per_year:  1 = halvårlig afgift (default), 2 = årlig afgift.

    Returnerer samlet afgift i kr.
    """
    t_date = date.fromisoformat(t)
    year = date.fromisoformat(f).year
    fuel = valider_fuel_type(fuel_type)
    valider_maal("kml", kml)
    koretoj = koretoj.lower()

    if koretoj not in ("person", "vare"):
        raise ValueError(f"koretoj skal være 'person' eller 'vare', fik {koretoj!r}")

    if fuel == "el" and _fritaget(elbil_afgiftsfritagelse, t_date, year):
        return 0
    if fuel == "brint" and _fritaget(brintbil_afgiftsfritagelse, t_date, year):
        return 0

    if fuel == "diesel":
        rows = active(B_person if koretoj == "person" else B_vare, t_date)
        _, forbrug_sats, udligning_sats = lookup_row(rows, kml)
        afrund_udligning = _afrunding_udligning(t_date)
        udligning = afrund_udligning(
            udligning_sats * _regulering(reguleringstabel_dieseludligning, t_date, year))
    else:
        rows = active(A_person if koretoj == "person" else A_vare, t_date)
        _, forbrug_sats = lookup_row(rows, kml)
        udligning = 0

    forbrug = afrund10(
        forbrug_sats * _regulering(reguleringstabel_forbrugsafgift, t_date, year))

    return (forbrug + udligning) * per_year


def plot_afgift_udvikling(fuel_type, kml, t, koretoj="person", fig=None, per_year=1,
                          **layout_kwargs):
    """Plot hvordan den periodiske afgift for en specifik bil er tiltænkt at
    udvikle sig hen over kalenderåret f, som loven stod på tidspunkt t.

    fuel_type:     'benzin', 'diesel', 'el', 'phev' eller 'brint'.
    kml:           brændstofforbrug i km/liter (definerer bilen sammen med fuel_type).
    t:             datostreng ELLER liste af datostrenge — én linje pr. t
                   (viser hvordan den tiltænkte fremtidige bane flytter sig når
                   lovgivningen ændres).
    koretoj:       'person' (default) eller 'vare'.
    fig:           eksisterende plotly-figur der tilføjes til; oprettes hvis None.
    per_year:      1 = kr/halvår (default), 2 = kr/år.
    layout_kwargs: sendes videre til fig.update_layout(...) (fx template,
                   width, height, font) så figuren kan tilpasses render-setup.

    Returnerer plotly-figuren (kald fig.show() for at vise den).
    """
    ts = [t] if isinstance(t, str) else list(t)

    # Fælles x-akse: kalenderårene i begge gældende reguleringstabeller
    # (udligningen løber et år længere frem end forbrugsafgiften).
    years = sorted(set(table_years(reguleringstabel_forbrugsafgift, ts))
                   | set(table_years(reguleringstabel_dieseludligning, ts)))

    return plot_udvikling(
        lambda ti, fi: kml_periodisk_afgift(fuel_type, kml, ti, fi,
                                            koretoj=koretoj, per_year=per_year),
        ts, years,
        titel=f"Periodisk afgift – {fuel_type}, {kml} km/l ({koretoj}bil)",
        y_titel="Afgift (kr/år)" if per_year == 2 else "Afgift (kr/halvår)",
        fig=fig, **layout_kwargs,
    )


def plot_afgift_over_tid(fuel_type, kml, koretoj="person", start=None, end=None,
                         fig=None, per_year=1, **layout_kwargs):
    """Plot den faktisk gældende periodiske afgift, som den udvikler sig over
    kalendertid: for hver dato d beregnes afgiften med t = f = d.

    Dvs. den til enhver tid gældende lovgivning (t) anvendt på det aktuelle
    kalenderår (f) — modsat plot_afgift_udvikling der fastholder t og varierer f.

    fuel_type:     'benzin', 'diesel', 'el', 'phev' eller 'brint'.
    kml:           brændstofforbrug i km/liter.
    koretoj:       'person' (default) eller 'vare'.
    start / end:   datostrenge for tidsvinduet; default = tidligste
                   ikrafttrædelsesdato hhv. 31. dec i seneste reguleringsår.
    fig:           eksisterende plotly-figur; oprettes hvis None.
    per_year:      1 = kr/halvår (default), 2 = kr/år.
    layout_kwargs: sendes videre til fig.update_layout(...).

    Perioder uden gældende tabel — fx hullet i B_person/B_vare mellem
    2018-07-01 og 2018-09-13 — vises som brud i kurven og rapporteres på stdout.

    Returnerer plotly-figuren (kald fig.show() for at vise den).
    """
    starts = table_starts(A_person, A_vare, B_person, B_vare,
                          reguleringstabel_forbrugsafgift,
                          reguleringstabel_dieseludligning)
    lo = date.fromisoformat(start) if start else min(starts)
    if end:
        hi = date.fromisoformat(end)
    else:
        hi = date(max_reguleringsaar(reguleringstabel_forbrugsafgift,
                                     reguleringstabel_dieseludligning), 12, 31)

    return plot_over_tid(
        lambda ti, fi: kml_periodisk_afgift(fuel_type, kml, ti, fi,
                                            koretoj=koretoj, per_year=per_year),
        break_dates(starts, lo, hi),
        navn=f"{fuel_type}, {kml} km/l ({koretoj})",
        titel=f"Faktisk gældende periodisk afgift over tid (t = f) – "
              f"{fuel_type}, {kml} km/l ({koretoj}bil)",
        y_titel="Afgift (kr/år)" if per_year == 2 else "Afgift (kr/halvår)",
        fig=fig, **layout_kwargs,
    )


if __name__ == "__main__":
    # Demo: den tiltænkte udvikling for en benzinbil (15 km/l) set fra tre
    # forskellige lovgivningstidspunkter.
    plot_afgift_udvikling("Benzin", 15, t=["2018-09-13", "2021-01-01", "2025-05-28"]).show()

    # Demo: den faktisk gældende afgift over tid (t = f) for samme bil.
    plot_afgift_over_tid("Benzin", 15).show()
