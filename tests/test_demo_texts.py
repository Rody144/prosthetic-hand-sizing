import sys
from pathlib import Path

from hand_sizing import checks
from hand_sizing.designs import ARMS, DESIGNS

sys.path.insert(0, str(Path(__file__).parents[1] / "space"))
from texts import TEXTS  # noqa: E402


def test_both_languages_have_the_same_texts():
    en, ar = TEXTS["en"], TEXTS["ar"]
    assert en.keys() == ar.keys()
    assert en["errors"].keys() == ar["errors"].keys()


def test_every_warning_is_translated():
    warnings = {checks.CUT_OFF, checks.HIDDEN_TIP, checks.ODD_SHAPE, checks.UNSTABLE, checks.UNSURE_CARD}
    for t in TEXTS.values():
        assert set(t["problems"]) == warnings


def test_print_steps_fill_in_the_size():
    for t in TEXTS.values():
        for steps in t["print_it"].values():
            assert "135" in steps.format(percent=135)
        assert "66" in t["before"].format(inside=66.3)
        assert "135%" in t["scale"].format(percent=135)
        assert "132%" in t["why"].format(width=131.8, length=141.7)


def test_every_design_has_its_texts():
    for t in TEXTS.values():
        assert t["print_it"].keys() == DESIGNS.keys()
        for texts in (t["designs"], t["credit"]):
            assert texts.keys() == {**DESIGNS, **ARMS}.keys()
        for name, design in DESIGNS.items():
            assert design.url in t["print_it"][name]


def test_arm_steps_fill_in_the_hand_and_link_its_page():
    for t in TEXTS.values():
        for forearm in t["arm_forearm"].values():
            steps = t["arm_steps"].format(hand=186, forearm=forearm)
            assert "186" in steps and forearm in steps
            assert ARMS["unlimbited-arm"].url in steps
        assert "120" in t["arm_limit"].format(length=120.2, low=135, high=230)
