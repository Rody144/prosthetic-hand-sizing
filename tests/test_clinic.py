import sys
from pathlib import Path

import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))

import app  # noqa: E402
import sheet  # noqa: E402
from sheet import PAGE  # noqa: E402

HAND = {"length": 180.4, "palm": 80.2, "trusted": True}
TAPE = ("16", "33", "39", "", "")


@pytest.fixture
def pages(monkeypatch):
    # what is written on each page, and how far down it goes
    made = []

    class Watched(sheet.Page):
        def __init__(self, rtl):
            super().__init__(rtl)
            self.lines = []
            made.append(self)

        def write(self, text, *args, **kwargs):
            self.lines.append(text)
            super().write(text, *args, **kwargs)

    monkeypatch.setattr(sheet, "Page", Watched)
    return made


def make(lang="ar", tool=None, age="7", tape=TAPE, **answers):
    values = [answers.get(key, [] if key in ("now", "want", "visit") else None) for key in app.CLINIC]
    text, page = app.make_clinic_page(tool, age, *values, *tape, lang)
    return text, page["value"]


def test_arabic_answers_come_out_in_english(pages):
    text, path = make(side="left", level="above", now=["pain"], want=["work", "eat"], tool=HAND)
    assert Path(path).read_bytes().startswith(b"%PDF") and text == app.TEXTS["ar"]["clinic_ready"]
    english, arabic = pages
    shown = "\n".join(english.lines)
    assert "Between the elbow and the shoulder" in english.lines and "Left" in english.lines and "7" in english.lines
    assert "Eating and drinking / Work" in english.lines and "180 mm" in shown and "16.0 cm" in shown
    assert not any("\u0600" <= c <= "\u06ff" for c in shown)
    assert "بين الكوع والكتف" in arabic.lines and len(arabic.lines) == len(english.lines)
    assert not any("more than one" in line for line in english.lines)


def test_english_is_one_page(pages):
    assert make("en", side="right", level="palm")[1] and len(pages) == 1
    assert app.TEXTS["en"]["clinic_page"]["empty"] in pages[0].lines


def test_what_needs_a_doctor_comes_first(pages):
    text, _ = make(side="left", level="above", now=["fine", "infection", "wound"])
    assert text.startswith(app.TEXTS["ar"]["clinic_urgent"])
    assert "red, hot" in pages[0].lines[2] and "wound" in pages[0].lines[2]
    assert "None of these" not in "\n".join(pages[0].lines)
    assert "clinic visit" not in make("en", side="left", level="above", now=["wound"])[0]


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_what_is_missing(lang, pages):
    ask = app.TEXTS[lang]["clinic_ask"]
    assert ask["level"][0] in make(lang)[0] and ask["side"][0] in make(lang, level="palm")[0]
    assert make(lang, age="abc", side="left", level="palm") == (app.TEXTS[lang]["clinic_odd_age"], None)
    # a photo the tool isn't sure about doesn't go to a clinic
    make(lang, tool={**HAND, "trusted": False}, side="left", level="palm", tape=[""] * 5)
    assert app.TEXTS["en"]["clinic_page"]["numbers"] not in pages[0].lines


def test_the_longest_page_fits(pages):
    everything = {key: list(app.TEXTS["en"]["clinic_ask"][key][1]) for key in ("now", "want", "visit")}
    make(tool=HAND, tape=("16", "33", "39", "34", "31"), side="both", level="above", cause="skip", since="year", before="stopped", **everything)
    assert len(pages) == 2 and all(page.y < PAGE[1] - 40 for page in pages)


def test_both_languages_have_the_same_questions():
    english, arabic = app.TEXTS["en"], app.TEXTS["ar"]
    assert tuple(english["clinic_ask"]) == tuple(arabic["clinic_ask"]) == app.CLINIC
    for key in app.CLINIC:
        assert english["clinic_ask"][key][1].keys() == arabic["clinic_ask"][key][1].keys()
    assert english["clinic_page"].keys() == arabic["clinic_page"].keys()
