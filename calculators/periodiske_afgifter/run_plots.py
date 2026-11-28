"""
Genererer nogle plots for arketypiske biler under forskellige afgifts-regimer.
"""

# Gør filen kørbar direkte (IDE / #%%-celler): sæt data/ på sys.path og angiv
# pakkenavnet, så regimemodulernes relative imports kan resolves.
if __package__ in (None, ""):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
    __package__ = "calculators.periodiske_afgifter"

from . import kmprliter_regime_foer as foer
from . import kmprliter_regime_efter as efter

# Almindelig dieselbil, 18 km/l — km/l-regimerne, dvs. indregistreret før
# 2021-07-01. Hvilket af de to der gælder afhænger af registreringsdatoen:
#   foer:  1997-07-01 -> 2017-10-03
#   efter: 2017-10-03 -> 2021-07-01
# Begge tegnes i samme figur, så forskellen mellem kohorterne kan aflæses.
kml = 25
fig = foer.plot_afgift_over_tid("diesel", kml, per_year=2)
fig = efter.plot_afgift_over_tid("diesel", kml, per_year=2, fig=fig)
fig.update_layout(title=f"Periodisk afgift over tid – diesel, {kml} km/l")
fig.show()