import numpy as np
import pytest

from hand_sizing.report import _label

BLUE, YELLOW = (255, 140, 0), (0, 230, 255)


@pytest.mark.parametrize("wrist, knuckles", [
    ((500, 700), (500, 400)),  # fingers up
    ((500, 300), (500, 600)),  # down
    ((100, 500), (400, 500)),  # sideways, the wrist close to the edge
    ((900, 980), (600, 980)),  # and in the corner
    ((990, 990), (780, 780)),
])
def test_the_two_numbers_stay_apart_and_inside(wrist, knuckles):
    photo = np.zeros((1000, 1000, 3), np.uint8)
    wrist, knuckles = np.float32(wrist), np.float32(knuckles)
    palm = _label(photo, "81 mm", knuckles, wrist, 36, YELLOW)
    length = _label(photo, "169 mm", wrist, 2 * wrist - knuckles, 36, BLUE, palm)
    assert (np.abs(palm[0] - length[0]) >= palm[1] + length[1]).any()
    for center, half in (palm, length):
        assert (center - half >= 0).all() and (center + half <= 1000).all()
