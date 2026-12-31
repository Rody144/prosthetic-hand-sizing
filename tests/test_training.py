import re
import sys
from pathlib import Path

import pytest
from PIL import ImageFont

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))

import app  # noqa: E402
import sheet  # noqa: E402
from sheet import PAGE  # noqa: E402


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_plan_is_all_on_the_page(lang):
    t, shown = app.TEXTS[lang], app.training(lang)
    assert all(title in shown and all(line in shown for line in lines) for title, lines in t["train_steps"].items())
    assert t["train_stop"] in shown and t["train_note"] in shown
    assert Path(app.training_page(lang)["value"]).read_bytes().startswith(b"%PDF")


def test_both_languages_have_the_same_plan():
    english, ours = app.TEXTS["en"], app.TEXTS["ar"]
    assert [len(v) for v in english["train_steps"].values()] == [len(v) for v in ours["train_steps"].values()]
    links = re.compile(r"\]\((http[^)]+)\)")
    assert links.findall(english["train_note"]) == links.findall(ours["train_note"])
    assert english["train_sheet"].keys() == ours["train_sheet"].keys()
    assert len(english["train_sheet"]["log"]) == len(ours["train_sheet"]["log"])


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_practice_page_fits(lang, monkeypatch):
    pages = []

    class Watched(sheet.Page):
        def __init__(self, rtl):
            super().__init__(rtl)
            pages.append(self)

    monkeypatch.setattr(sheet, "Page", Watched)
    app.training_page(lang)
    assert len(pages) == 1 and pages[0].y < PAGE[1] - 40
    # the words stop before the boxes
    font = ImageFont.truetype(str(sheet.FONTS / "DejaVuSans.ttf"), 22, layout_engine=ImageFont.Layout.BASIC)
    t = app.TEXTS[lang]["train_sheet"]
    room = PAGE[0] - 2 * sheet.MARGIN - 110 * len(t["when"])
    assert max(font.getlength(sheet.shaped(row, lang == "ar")) for row in t["log"]) < room
