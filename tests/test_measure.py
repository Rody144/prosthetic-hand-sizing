import numpy as np
import pytest

from hand_sizing.measure import (
    INDEX_MCP,
    MIDDLE_TIP,
    PINKY_MCP,
    WRIST,
    measure_hand,
    scaling_percent,
)


def test_measure_hand_uses_expected_landmarks():
    pts = np.zeros((21, 2))
    pts[WRIST] = (0, 0)
    pts[MIDDLE_TIP] = (0, 150)
    pts[INDEX_MCP] = (-30, 80)
    pts[PINKY_MCP] = (30, 80)

    m = measure_hand(pts)
    assert m.hand_length_mm == pytest.approx(150)
    assert m.knuckle_width_mm == pytest.approx(60)


def test_scaling_percent():
    assert scaling_percent(69, 60) == pytest.approx(115)
    with pytest.raises(ValueError):
        scaling_percent(60, 0)
