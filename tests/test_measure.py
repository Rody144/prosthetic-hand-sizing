import numpy as np
import pytest

from hand_sizing.measure import (
    INDEX_MCP,
    MIDDLE_DIP,
    MIDDLE_TIP,
    PINKY_MCP,
    TIP_BEYOND_POINT,
    WRIST,
    measure_hand,
    palm_line,
    scaling_percent,
)


def test_measure_hand_uses_expected_landmarks():
    pts = np.zeros((21, 2))
    pts[WRIST] = (0, 0)
    pts[MIDDLE_DIP] = (0, 130)
    pts[MIDDLE_TIP] = (0, 150)
    pts[INDEX_MCP] = (-30, 80)
    pts[PINKY_MCP] = (30, 80)

    m = measure_hand(pts)
    assert m.hand_length_mm == pytest.approx(150 * (1 + TIP_BEYOND_POINT))
    assert m.knuckle_width_mm == pytest.approx(60)


def test_palm_line_is_wider_and_centred_on_the_knuckles():
    pts = np.zeros((21, 2))
    pts[INDEX_MCP] = (-30, 80)
    pts[PINKY_MCP] = (30, 80)

    a, b = palm_line(pts)
    assert np.linalg.norm(a - b) == pytest.approx(60 * 1.38)
    assert (a + b) / 2 == pytest.approx([0, 80])
    assert a[0] < b[0]  # still index side first


def test_scaling_percent():
    assert scaling_percent(69, 60) == pytest.approx(115)
    with pytest.raises(ValueError):
        scaling_percent(60, 0)
