import sys
from pathlib import Path

from hand_sizing import checks

sys.path.insert(0, str(Path(__file__).parents[1] / "space"))
from texts import TEXTS  # noqa: E402


def test_both_languages_have_the_same_texts():
    en, ar = TEXTS["en"], TEXTS["ar"]
    assert en.keys() == ar.keys()
    assert en["errors"].keys() == ar["errors"].keys()


def test_every_warning_is_translated():
    warnings = {checks.CUT_OFF, checks.ODD_SHAPE, checks.UNSTABLE, checks.UNSURE_CARD}
    for t in TEXTS.values():
        assert set(t["problems"]) == warnings


def test_print_steps_fill_in_the_size():
    for t in TEXTS.values():
        assert "135" in t["print_it"].format(percent=135)
        assert "135%" in t["scale"].format(percent=135)
        assert "132%" in t["why"].format(width=131.8, length=141.7)
