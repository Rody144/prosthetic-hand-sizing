import numpy as np

from hand_sizing.checks import has_hidden_tip, has_odd_shape, is_cut_off, points_agree
from hand_sizing.measure import INDEX_MCP, MIDDLE_DIP, MIDDLE_MCP, MIDDLE_PIP, MIDDLE_TIP, PINKY_MCP, WRIST


def make_hand(length=170.0, width=62.0):
    p = np.full((21, 2), [200.0, 200.0])
    p[WRIST] = [200, 300]
    p[MIDDLE_TIP] = [200, 300 - length]
    p[INDEX_MCP] = [200 - width / 2, 210]
    p[PINKY_MCP] = [200 + width / 2, 210]
    return p


def test_normal_hand_passes():
    assert not has_odd_shape(make_hand())
    assert not is_cut_off(make_hand(), 400, 400)


def test_hand_seen_from_the_side_is_odd():
    assert has_odd_shape(make_hand(width=14))


def test_fingertip_outside_the_photo_is_cut_off():
    p = make_hand()
    p[MIDDLE_TIP] = [200, -40]
    assert is_cut_off(p, 400, 400)


def test_squeezed_fingertip_is_noticed():
    p = make_hand()
    p[[MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP]] = [[200, 210], [200, 165], [200, 137], [200, 116]]
    assert not has_hidden_tip(p)
    p[MIDDLE_TIP] = [200, 122]
    assert has_hidden_tip(p)
    assert has_hidden_tip(p * 0.7)  # a smaller hand gives the same answer


def test_points_agree_allows_small_changes_only():
    p = make_hand()
    assert points_agree(p, make_hand(length=175))
    assert not points_agree(p, make_hand(width=90))
    assert not points_agree(p, p + 100)  # same size but another place (a reflection)
