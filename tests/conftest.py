import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from calculators.registreringsafgift import regime_2007_2017, regime_2017_2020, regime_2021


def pytest_terminal_summary(terminalreporter):
    """Tjekliste over antagelser (TO_VERIFY), der skal kontrolleres manuelt."""
    tr = terminalreporter
    tr.section("Antagelser til manuel kontrol (TO_VERIFY)")
    for mod in (regime_2007_2017, regime_2017_2020, regime_2021):
        to_verify = getattr(mod, "TO_VERIFY", None)
        if not to_verify:
            tr.write_line(f"  ({mod.__name__.rsplit('.', 1)[-1]}: ingen TO_VERIFY-attribut)")
            continue
        for entry in to_verify:
            regime, hvad = entry[0], entry[1]
            kilde = entry[2] if len(entry) > 2 else "(ingen kilde angivet)"
            tr.write_line(f"  [ ] {regime}: {hvad}")
            tr.write_line(f"        Kilde: {kilde}")
