import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))

import app  # noqa: E402
import sheet  # noqa: E402
from arm import elbow_room, tape_mm, upper_from_height  # noqa: E402
from sheet import PAGE  # noqa: E402


def check(limb="", upper="", fore="", armpit="", middle="", tall="", side=None, lang="en"):
    text, page = app.check_arm(side, limb, upper, fore, armpit, middle, tall, lang)
    return text, page["value"]


def test_the_tape_is_read_the_way_people_write_it():
    for text in ("31.5", "31,5", "31.5 cm", "315", "315 mm", "٣١٫٥", "31.5 سم"):
        assert tape_mm(text, "upper") == 315
    assert tape_mm("45", "limb") == 450  # not 45 mm
    for text in ("", None, "abc", "0", "-20", "3", "nan", "inf"):
        assert tape_mm(text, "upper") is None


def test_room_for_an_elbow():
    assert elbow_room(160, 330) == (170, "yes")
    assert elbow_room(190, 330) == (140, "close")
    assert elbow_room(250, 330) == (80, "no")
    assert elbow_room(335, 330) == (0, "no")  # it ends at the elbow, and a tape can be a little off
    assert elbow_room(350, 330) is None
    # a guess from the height is less sure
    assert elbow_room(175, 330) == (155, "yes")
    assert elbow_room(175, 330, guessed=True) == (155, "close")


def test_a_guess_from_the_height_is_only_for_adults():
    assert upper_from_height(1700) == pytest.approx(350, abs=1)
    assert upper_from_height(1100) is None


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_an_arm_above_the_elbow(lang):
    t = app.TEXTS[lang]
    text, page = check("16", "33", "39", lang=lang)
    assert "48%" in text and "17" in text and "39.0" in text and t["arm_short"] not in text and t["arm_odd"] not in text
    assert Path(page).read_bytes().startswith(b"%PDF") and b"/Count 2" in Path(page).read_bytes()
    assert t["arm_short"] in check("8", "33", lang=lang)[0]
    assert t["arm_odd"] in check("16", "33", "17", lang=lang)[0]
    text, page = check("16", tall="170", lang=lang)
    assert "35.0" in text and page
    # nothing to print until the numbers make sense
    for wrong in (check(lang=lang), check("16", lang=lang), check("36", "30", lang=lang), check("16", "abc", lang=lang),
                  check("16", tall="110", lang=lang), check("16", "33", tall="9", lang=lang)):
        assert wrong[0] and wrong[1] is None


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_arm_page_fits(lang, monkeypatch):
    pages = []

    class Watched(sheet.Page):
        def __init__(self, rtl):
            super().__init__(rtl)
            pages.append(self)

    monkeypatch.setattr(sheet, "Page", Watched)
    # the longest one: a short arm, guessed from the height, everything else filled in
    check("12", "", "39", "34", "31", "170", "right", lang)
    check("8", "33", "17", "34", "31", "", "left", lang)
    assert len(pages) == 4  # two pages each time
    for page in pages:
        assert page.y < PAGE[1] - 40


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_language_has_every_arm_text(lang):
    keys = [k for k in app.TEXTS["en"] if k.startswith("arm_")]
    for key in keys:
        if key == "arm_tips":
            continue
        ours, english = app.TEXTS[lang][key], app.TEXTS["en"][key]
        assert type(ours) is type(english)
        if isinstance(english, dict):
            assert ours.keys() == english.keys()
            assert all(len(ours[k]) == len(english[k]) for k in english if isinstance(english[k], list))
    links = re.compile(r"\]\((http[^)]+)\)")
    assert links.findall(app.TEXTS[lang]["arm_open"]) == links.findall(app.TEXTS["en"]["arm_open"])
    # the titles are the keys here, so only the number of lines can be compared
    tips, english = app.TEXTS[lang]["arm_tips"], app.TEXTS["en"]["arm_tips"]
    assert [len(lines) for lines in tips.values()] == [len(lines) for lines in english.values()]
    assert all(line in app.arm_tips(lang) for lines in tips.values() for line in lines)
    ask, shown = app.TEXTS[lang]["arm_ask"], app.arm_questions(lang)
    assert all(line in shown for line in [*ask["questions"], *ask["stop"], *ask["care"]])
