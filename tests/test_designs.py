import pytest

from hand_sizing.designs import PHOENIX, UNLIMBITED_ARM, scale_for


def test_original_size_is_100_percent():
    s = scale_for(PHOENIX, 65, 135)
    assert s.percent == 100
    assert not s.far_apart


def test_width_decides_and_rounds_up():
    s = scale_for(PHOENIX, 82, 150)
    assert s.by_width == pytest.approx(126.2, abs=0.1)
    assert s.by_length == pytest.approx(111.1, abs=0.1)
    assert s.percent == 130


def test_very_different_width_and_length_is_flagged():
    assert scale_for(PHOENIX, 90, 135).far_apart


def test_arm_hand_length_stays_inside_what_its_page_accepts():
    assert UNLIMBITED_ARM.hand_setting(186.4) == 186
    assert UNLIMBITED_ARM.hand_setting(120) == 135
    assert UNLIMBITED_ARM.hand_setting(240) == 230
