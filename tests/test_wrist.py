from itertools import permutations

import numpy as np
import pytest

from hand_sizing.wrist import bend_angle, in_order, points_usable, wrist_enough


@pytest.mark.parametrize("angle", [0, 20, 45, 90])
def test_angle_is_the_same_from_any_side(angle):
    for turn in (0, 70, 180, 250):  # the photo can be taken from either side, and turned
        for way in (1, -1):
            a, b = np.radians(turn), np.radians(turn + way * angle)
            wrist = np.array([500, 400])
            forearm = wrist - 300 * np.array([np.cos(a), np.sin(a)])
            palm = wrist + 90 * np.array([np.cos(b), np.sin(b)])
            assert bend_angle(forearm, wrist, palm) == pytest.approx(angle, abs=1e-6)


def test_points_that_cannot_be_right():
    shape = (900, 1200, 3)
    assert points_usable([(100, 400), (500, 400), (650, 500)], shape)
    assert not points_usable([(100, 400), (500, 400), (505, 402)], shape)  # tapped twice
    assert not points_usable([(100, 400), (500, 400), (200, 420)], shape)  # folded back on the arm


def test_the_clicks_can_come_in_any_order():
    for angle in (5, 45, 85):
        a = np.radians(angle)
        points = [(200, 400), (500, 400), (500 + 90 * np.cos(a), 400 + 90 * np.sin(a))]
        for order in permutations(points):
            assert in_order(order)[1] == points[1]
            assert bend_angle(*in_order(order)) == pytest.approx(angle)


def test_close_to_the_limit_is_not_a_yes():
    assert wrist_enough(60, 45) == "yes"
    assert wrist_enough(60, 32) == wrist_enough(28, 60) == "unsure"
    assert wrist_enough(12, 60) == wrist_enough(60, 12) == "no"
