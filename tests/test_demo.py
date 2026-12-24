import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))
from app import middle, too_different  # noqa: E402
from sheet import PAGE, save_sheet  # noqa: E402


def make_photo(length, palm=82.0):
    return {"length": length, "knuckles": palm / 1.38, "palm": palm, "hand": "Right"}


def test_one_bad_photo_does_not_pull_the_middle():
    assert middle([make_photo(180), make_photo(182), make_photo(230)])["length"] == 182


def test_photos_that_disagree():
    assert not too_different([make_photo(180)])
    assert not too_different([make_photo(180), make_photo(186)])
    assert too_different([make_photo(180), make_photo(200)])
    assert not too_different([make_photo(180), make_photo(200), make_photo(182)])  # two against one
    assert too_different([make_photo(160), make_photo(180), make_photo(200)])


@pytest.mark.parametrize("rtl", [False, True])
def test_everything_fits_on_the_page(tmp_path, rtl, monkeypatch):
    import sheet
    from hand_sizing.designs import ARMS, DESIGNS
    from texts import SPACE, TEXTS

    t = TEXTS["ar" if rtl else "en"]
    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    lines = [t["length"], t["palm"], t["sheet_photos"], t["sheet_design"], ARMS["unlimbited-arm"].url, t["sheet_forearm"], t["sheet_upper_arm"], t["sheet_side"]]
    for before in (t["arm_before"], t["before"].format(inside=66)):
        path = tmp_path / "result.pdf"
        save_sheet(path, np.zeros((1600, 1200, 3), np.uint8), t["arm_title"].format(hand=190), t["sheet_name"], lines, before, [t["note"], SPACE], rtl)
        assert path.read_bytes().startswith(b"%PDF")
        assert pages[-1].y < PAGE[1] - 40
