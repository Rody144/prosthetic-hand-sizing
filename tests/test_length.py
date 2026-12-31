import sys
from pathlib import Path

import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))

import app  # noqa: E402
from arm import forearm_change  # noqa: E402


def check(fore="", device="", part="", upper="", device_upper="", lang="en"):
    return app.check_length(fore, device, part, upper, device_upper, lang)


def test_how_much_to_change_the_forearm():
    assert forearm_change(440, 460) == (-30, -40)  # 2 cm too long, so it lands 1 to 2 cm shorter
    assert forearm_change(440, 380) == (40, 50)
    for device in (410, 425, 440):  # 1 to 2 cm shorter, and what a tape can be off
        assert forearm_change(440, device) is None
    # whatever it says, the next print is a good one
    for device in range(345, 540, 5):
        change = forearm_change(440, device)
        assert not change or all(forearm_change(440, device + v) is None for v in change)


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_length_of_the_device(lang):
    t = app.TEXTS[lang]
    text = check("44", "46", "24", lang=lang)
    assert text.startswith(t["length_change"]["shorter"][:8]) and "3.0" in text and "4.0" in text
    assert "20.0" in text and "21.0" in text  # the new piece
    assert text.endswith(f"*{t['length_note']}*")
    assert check("44", "38", lang=lang).startswith(t["length_change"]["longer"][:8])
    assert t["length_part_odd"] in check("44", "50", "8", lang=lang)
    good = check("44", "42.5", "24", "31", "31.5", lang)
    assert good.startswith(t["length_good"][:12]) and t["length_elbow"]["level"] in good and "24.0" not in good
    assert "3.0" in check("44", "42.5", "", "31", "34", lang)
    assert t["length_elbow"]["higher"][:12] in check("44", "42.5", "", "31", "28", lang)


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_numbers_that_can_not_be_right(lang):
    t = app.TEXTS[lang]
    assert check("44", lang=lang) == check(lang=lang) == t["length_need"]
    assert check("44", "42", "", "31", lang=lang) == t["length_both"]
    assert check("44", "20", lang=lang) == t["length_again"] == check("44", "42", "", "20", "40", lang)
    assert t["length_fields"]["part"][0] in check("44", "46", "abc", lang=lang)


def test_the_length_texts_are_in_both_languages():
    english, arabic = app.TEXTS["en"], app.TEXTS["ar"]
    for key in (k for k in english if k.startswith("length_")):
        assert type(english[key]) is type(arabic[key])
        if isinstance(english[key], dict):
            assert english[key].keys() == arabic[key].keys()
