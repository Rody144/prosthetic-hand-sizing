import csv
import sys
from pathlib import Path

import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))

import app  # noqa: E402

NOTES = app.TEXTS["en"]["people_notes"]


def table(text, lang="en"):
    shown, file = app.size_people(text, lang)
    with open(file["value"], encoding="utf-8-sig", newline="") as f:
        return shown, list(csv.reader(f))[1:]


def test_same_size_as_for_one_person():
    _, rows = table("A1, 34, 78, 180\nA2, 7, 62, 140")
    for row, (palm, length) in zip(rows, [(78, 180), (62, 140)]):
        assert row[1] == f"{app.scale_for(app.DESIGNS['phoenix'], palm, length).percent}%"
    assert rows[0][2] == "" and rows[1][2] == f"{app.growth_plan('phoenix', 62, 7)[1][2]}%"


@pytest.mark.parametrize("text", [
    "A1,7,62,140", "A1\t7\t62\t140", "A1;7;6,2;14", "A1، ٧، ٦٢، ١٤٠", "Code,Age,Palm,Length\nA1,7,62,140", "\n\nA1\t7\t62\t140\tlikes football\n",
])
def test_ways_to_paste(text):
    assert [[*row[:2], *row[4:]] for row in table(text)[1]] == [["A1", "100%", "7", "62", "140"]]


@pytest.mark.parametrize("line, note, sized", [
    ("A1, 7", "line", False),
    ("A1, 7, 6,2, 14", "line", False),
    ("A1, 7, , 140", "palm", False),
    ("A1, 7, 620, 140", "palm", False),
    ("A1, 7, 140, 62", "swapped", False),
    ("A1, 30, 180, 78", "swapped", False),
    ("A1, 30, 100, 90", "swapped", False),
    ("A1, 2, 50, 110", "young", False),
    ("A1, seven, 62, 140", "age", True),
    ("A1, 7, 62, long", "length", True),
    ("A1, 30, 62, 190", "apart", True),
    ("A1, 14, 75, 165", "teen", True),
    ("A1, 4, 52, 115", "range", True),
    ("A1, 40, 110, 215", "range", True),
])
def test_what_to_look_at(line, note, sized):
    shown, [row] = table(line)
    assert row[3] == NOTES[note] and bool(row[1]) == sized
    assert ("to look at first" in shown) == (note != "teen")


def test_length_and_age_can_be_missing():
    _, rows = table("1,,78,\n2,,78")
    assert all(row[1] == "120%" and row[3] == "" for row in rows)


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_names_are_left_out(lang):
    shown, rows = table("Sara Ali, 30, 78, 180\nمنى, 30, 78, 180\n=1+1, 30, 78, 180\n<b>1</b>, 30, 78, 180\nB4, 30, 78, 180", lang)
    line = app.TEXTS[lang]["people_line"]
    assert [row[0] for row in rows] == [*(line.format(n=n) for n in range(1, 5)), "B4"]
    assert "Sara" not in shown and "منى" not in shown and "=1" not in shown
    assert app.TEXTS[lang]["people_dropped"] in shown


def test_totals_and_repeated_codes():
    shown, rows = table("A1, 30, 78, 180\nA1, 30, 77, 180\nA3, 30, 65, 140\nA4, 30, , ")
    assert "3 of 4" in shown and "**100%** × 1" in shown and "**120%** × 2" in shown
    assert [NOTES["twice"] in row[3] for row in rows] == [True, True, False, False]


def test_nothing_or_too_much():
    assert app.size_people(" \n", "en")[0] == app.TEXTS["en"]["people_none"]
    assert app.size_people("Code, Age, Palm", "en")[1]["visible"] is False
    many = "\n".join(f"{n}, 30, 78, 180" for n in range(app.MOST_PEOPLE + 1))
    assert str(app.MOST_PEOPLE) in app.size_people(many, "en")[0]
    assert len(table(many.split("\n", 1)[1])[1]) == app.MOST_PEOPLE


def test_files_are_gone_within_an_hour():
    # the page promises it
    assert sum(app.demo.delete_cache) <= 3600
