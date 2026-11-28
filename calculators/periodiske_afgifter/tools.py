"""
Fælles værktøjskasse for regimefilerne (co2_regime, kmprliter_regime_foer/-efter).

Datastrukturerne i regimefilerne er bitemporale: hvert element i en satstabel eller
en reguleringstabel har form

    [(start, slut), payload]

hvor (start, slut) angiver hvornår payload'en var gældende lovgivning. Start er
inklusiv, slut er eksklusiv, og slut=None betyder åben (gælder fremad).

Afgiften slås derfor op langs to tidsmargener (begge angivet som datostrenge):

    t : hvilken lovgivning der var gældende (vælger både satstabel og
        reguleringstabeller via (start, slut)).
    f : hvilket kalenderår afgiften beregnes for, som loven var *tiltænkt*
        på tidspunkt t (indekserer reguleringstabellen der var gældende på t).

Det er skellet mellem "hvad står der i loven nu" og "hvad sagde loven dengang om
fremtiden" — og det er præcis den skelnen der gør det muligt at spore ændringerne
i afgiftssystemet over tid.

Satstabellerne er sorteret faldende efter nedre grænse, og opslaget er altid
"første række hvor grænsen <= køretøjets værdi". Det gælder både g CO2/km
(CO2-regimet) og km/l (km/l-regimerne), så `lookup_row` kan bruges begge steder.
"""

import math
import numbers
from datetime import date

# --- Fejlhåndtering -----------------------------------------------------

class NaNInAfgiftError(ValueError):
    """Fejlkode for uforudsete NaN-værdier i afgiften."""
    pass

class IngenSatsFundetError(ValueError):
    """Fejlkode for at ingen sats fundet for en given værdi."""
    pass


# --- Inputvalidering ----------------------------------------------------

def valider_fuel_type(fuel_type):
    """Drivmidlet med små bogstaver; fejler for ukendte drivmidler.
    Der trimmes ikke for mellemrum, så fx 'diesel ' afvises i stedet for at
    blive beskattet som benzin."""
    tilladte = ("benzin", "diesel", "el", "phev", "brint")
    if not isinstance(fuel_type, str):
        raise TypeError(f"fuel_type skal være en streng, fik {fuel_type!r}")
    fuel = fuel_type.lower()
    if fuel not in tilladte:
        raise ValueError(f"Ukendt fuel_type {fuel_type!r}. Brug en af {tilladte}.")
    return fuel


def valider_maal(navn, value):
    """Fejler, medmindre value er et endeligt, ikke-negativt tal (fx kml eller co2)."""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise TypeError(f"{navn} skal være et tal, fik {value!r} ({type(value).__name__})")
    if not math.isfinite(value):
        raise ValueError(f"{navn} skal være et endeligt tal, fik {value!r}")
    if value < 0:
        raise ValueError(f"{navn} kan ikke være negativ, fik {value!r}")


# --- Afrunding ----------------------------------------------------------
# Lovgivningen bruger to forskellige afrundingsregler; hvilken der gælder afhænger
# af hvilket stykke i loven beløbet reguleres efter.

def afrund10(x):
    """'afrundes opad til nærmeste hele kronebeløb, der er deleligt med ti'.
    round(x, 6) fjerner flydende-komma-støj (fx 14_529.92 der ellers kan blive
    14_529.9200001)."""
    return math.ceil(round(x, 6) / 10) * 10


def near10(x):
    """'afrundes til NÆRMESTE hele kronebeløb, der er deleligt med ti'."""
    return round(round(x, 6) / 10) * 10


# --- Bitemporalt opslag -------------------------------------------------

def active(entries, on_date):
    """Returnerer payload for det element hvis (start, slut) indeholder on_date.
    start er inklusiv, slut er eksklusiv, slut=None betyder åben (gælder fremad).
    on_date er en datetime.date."""
    for (start, slut), table in entries:
        lo = date.fromisoformat(start)
        hi = date.fromisoformat(slut) if slut is not None else None
        if lo <= on_date and (hi is None or on_date < hi):
            return table
    raise IngenSatsFundetError(f"Ingen gældende tabel fundet for {on_date.isoformat()}")


def lookup_row(rows, value):
    """Første række (tabellen er sorteret faldende efter nedre grænse) hvor
    grænsen <= value. Returnerer hele rækken, inkl. grænsen som første element."""
    for row in rows:
        if row[0] <= value:
            return row
    raise IngenSatsFundetError(f"Ingen sats fundet for {value}")


def regulering(reg_entries, t, year):
    """Reguleringsfaktor for et kalenderår ud fra tabellen der var gældende på t.
    Årstal uden for tabellen klampes: under mindste år -> 1.0 (basisår);
    på/over største år -> største års faktor (jf. 'fra og med kalenderåret X ...',
    som videreføres fremadrettet)."""
    tabel = active(reg_entries, t)
    years = sorted(int(y) for y in tabel)
    if year < years[0]:
        return 1.0
    if year >= years[-1]:
        return tabel[str(years[-1])]
    return tabel[str(year)]


# --- Udledte tidsakser --------------------------------------------------

def table_starts(*entry_lists):
    """Alle ikrafttrædelsesdatoer på tværs af de angivne entry-lister."""
    starts = set()
    for entries in entry_lists:
        for (start, _), _ in entries:
            starts.add(date.fromisoformat(start))
    return starts


def table_years(reg_entries, ts):
    """Foreningsmængden af kalenderår i de reguleringstabeller der er aktive på
    hvert af tidspunkterne i ts. Bruges som fælles x-akse i plot_udvikling.

    Tidspunkter uden gældende reguleringstabel springes over — fx et t der
    ligger før den første regulering overhovedet blev lovgivet, hvor
    satstabellen gælder ureguleret. Er ingen af tidspunkterne dækket, bruges
    alle år der optræder i entries, så aksen ikke bliver tom."""
    years = set()
    for ti in ts:
        try:
            years.update(int(y) for y in active(reg_entries, date.fromisoformat(ti)))
        except ValueError:
            continue
    if not years:
        years.update(int(y) for (_, tab) in reg_entries for y in tab)
    return sorted(years)


def max_reguleringsaar(*reg_entry_lists):
    """Seneste kalenderår der optræder i nogen af reguleringstabellerne."""
    return max(int(y) for entries in reg_entry_lists for (_, tab) in entries for y in tab)


def break_dates(starts, lo, hi):
    """Bruddatoer i [lo, hi]: afgiften er trinvis konstant og skifter kun ved
    (a) årsskifte (f skifter kalenderår) og (b) ikrafttrædelsesdatoer (t skifter
    lovgivning)."""
    breaks = {lo, hi}
    breaks.update(s for s in starts if lo <= s <= hi)
    breaks.update(date(yr, 1, 1) for yr in range(lo.year, hi.year + 1)
                  if lo <= date(yr, 1, 1) <= hi)
    return sorted(breaks)


# --- Generiske plots ----------------------------------------------------
# Begge tager et kald afgift_fn(t, f) -> kr, så de kan bruges af alle regimer.
# plotly importeres inde i funktionerne, så `import tools` ikke kræver plotly.

def _serie(afgift_fn, punkter):
    """Beregn y-værdier for en række (t, f)-par.

    Hvor der ikke findes en gældende tabel — fx i huller i lovgrundlaget —
    indsættes None, så plotly tegner et brud i kurven i stedet for at hele
    figuren vælter. Returnerer (y, mangler), hvor mangler beskriver hullerne."""
    y, mangler = [], []
    for t_arg, f_arg in punkter:
        try:
            y.append(afgift_fn(t_arg, f_arg))
        except ValueError as exc:
            y.append(None)
            mangler.append(f"  t={t_arg}, f={f_arg}: {exc}")
    return y, mangler


def _rapporter(mangler, navn):
    if mangler:
        print(f"{navn}: {len(mangler)} datapunkt(er) uden gældende tabel — vises som brud:")
        for linje in mangler:
            print(linje)


def plot_udvikling(afgift_fn, ts, aar, titel, y_titel, fig=None, **layout_kwargs):
    """Plot hvordan afgiften for en specifik bil er *tiltænkt* at udvikle sig hen
    over kalenderåret f, som loven stod på tidspunkt t. Én linje pr. t — det viser
    hvordan den tiltænkte fremtidige bane flytter sig når lovgivningen ændres.

    afgift_fn:     kald (t, f) -> kr, hvor både t og f er datostrenge.
    ts:            liste af lovgivningstidspunkter (datostrenge), én linje hver.
    aar:           kalenderårene på x-aksen.
    fig:           eksisterende plotly-figur der tilføjes til; oprettes hvis None.
    layout_kwargs: sendes videre til fig.update_layout(...).
    """
    import plotly.graph_objects as go

    if fig is None:
        fig = go.Figure()

    for ti in ts:
        y, mangler = _serie(afgift_fn, [(ti, f"{yr}-06-01") for yr in aar])
        _rapporter(mangler, f"plot_udvikling (t = {ti})")
        fig.add_trace(go.Scatter(
            x=list(aar), y=y, mode="lines+markers", line_shape="hv", name=f"t = {ti}",
        ))

    fig.update_layout(
        title=titel,
        xaxis_title="Kalenderår (f)",
        yaxis_title=y_titel,
        legend_title="Lovgivningstidspunkt",
        **layout_kwargs,
    )
    fig.update_xaxes(dtick=1)

    return fig


def plot_over_tid(afgift_fn, datoer, navn, titel, y_titel, fig=None, **layout_kwargs):
    """Plot den *faktisk gældende* afgift, som den udvikler sig over kalendertid:
    for hver dato d beregnes afgiften med t = f = d. Dvs. den til enhver tid
    gældende lovgivning anvendt på det aktuelle kalenderår — modsat plot_udvikling
    der fastholder t og varierer f.

    afgift_fn:     kald (t, f) -> kr, hvor både t og f er datostrenge.
    datoer:        bruddatoerne der skal evalueres (datetime.date), fx fra break_dates.
    navn:          navn på kurven i legenden.
    fig:           eksisterende plotly-figur; oprettes hvis None.
    layout_kwargs: sendes videre til fig.update_layout(...).
    """
    import plotly.graph_objects as go

    y, mangler = _serie(afgift_fn, [(d.isoformat(), d.isoformat()) for d in datoer])
    _rapporter(mangler, f"plot_over_tid ({navn})")

    if fig is None:
        fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=list(datoer), y=y, mode="lines", line_shape="hv", name=navn,
    ))
    fig.update_layout(
        title=titel,
        xaxis_title="Tid (t = f)",
        yaxis_title=y_titel,
        **layout_kwargs,
    )

    return fig


def regulate_table(A=None, B=None, adjust_forbrugsafgift: float = 1.0,
                   adjust_dieseludligning: float = 1.0, afrund_fn=afrund10,
                   afrund_udligning_fn=None):
    """Regulerer en hel satstabel med de angivne faktorer — dvs. omsætter
    stk.1-basisbeløbene til de beløb der faktisk opkræves i et kalenderår.

    Tabellen er en rå liste af rækker (som returneret af `active`), ikke en
    bitemporal entry-liste. Typisk brug:

        rows = active(B_person, date.fromisoformat(t))
        tabel = regulate_table(B=rows,
                               adjust_forbrugsafgift=regulering(reg_forbrug, t, aar),
                               adjust_dieseludligning=regulering(reg_udligning, t, aar))

    A:  benzintabel, rækker (nedre grænse, forbrugsafgift). Kun forbrugsafgiften
        reguleres — der er ingen udligningsafgift.
    B:  dieseltabel, rækker (nedre grænse, forbrugsafgift, udligningsafgift).
        De to beløb reguleres hver med sin egen faktor.

    Præcis én af A/B skal angives.

    afrund_fn:           afrunding af forbrugsafgiften; default afrund10 ('opad').
    afrund_udligning_fn: afrunding af udligningsafgiften. Default = afrund_fn.
        Udligningen følger ikke altid samme regel som forbrugsafgiften: stk. 6
        (nettoprisindeks 2016-2020) afrunder opad, mens stk. 12 (+20,7 pct. fra
        2021-02-15) afrunder til NÆRMESTE tier. Forskellen er reel — 1180 x 1,207
        = 1424,26 giver 1420 med near10 (som den offentliggjorte 2024-tabel) men
        1430 med afrund10.

    Nedre grænser videreføres uændret; kun beløbene reguleres. Returnerer en ny
    liste i samme rækkefølge (faldende efter nedre grænse), så resultatet kan
    bruges direkte med `lookup_row`.
    """
    if (A is None) == (B is None):
        raise ValueError("Angiv præcis én af A (benzin) eller B (diesel)")

    rund_udligning = afrund_udligning_fn or afrund_fn

    if A is not None:
        for i, row in enumerate(A):
            if len(row) != 2:
                raise ValueError(
                    f"A-tabel: række {i} har {len(row)} felter, forventede 2 "
                    f"(nedre grænse, forbrugsafgift): {row}")
        return [(graense, afrund_fn(forbrug * adjust_forbrugsafgift))
                for graense, forbrug in A]

    for i, row in enumerate(B):
        if len(row) != 3:
            raise ValueError(
                f"B-tabel: række {i} har {len(row)} felter, forventede 3 "
                f"(nedre grænse, forbrugsafgift, udligningsafgift): {row}")
    return [(graense,
             afrund_fn(forbrug * adjust_forbrugsafgift),
             rund_udligning(udligning * adjust_dieseludligning))
            for graense, forbrug, udligning in B]