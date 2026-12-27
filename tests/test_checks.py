import numpy as np

from hand_sizing.checks import camera_distance, has_hidden_tip, has_odd_shape, height_correction, off_from_height, is_cut_off, is_palm_up, likely_range, points_agree
from hand_sizing.measure import INDEX_MCP, MIDDLE_MCP, MIDDLE_TIP, PINKY_MCP, RING_MCP, WRIST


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


def make_fingers(middle, neighbours=(41, 25, 19)):
    # each finger is a straight line up from its knuckle, given as the lengths of its three parts
    p = make_hand()
    for x, knuckle, parts in ((180, INDEX_MCP, neighbours), (200, MIDDLE_MCP, middle), (220, RING_MCP, neighbours)):
        p[knuckle : knuckle + 4] = [[x, 210 - y] for y in np.cumsum([0, *parts])]
    return p


def test_squeezed_fingertip_is_noticed():
    assert not has_hidden_tip(make_fingers((45, 28, 21)))
    squeezed = make_fingers((45, 28, 15))
    assert has_hidden_tip(squeezed)
    assert has_hidden_tip(squeezed * 0.7)  # a smaller hand gives the same answer


def test_middle_finger_shorter_than_its_neighbours_is_noticed():
    # palm up, the last part still looks normal but the whole finger is too short
    assert not has_hidden_tip(make_fingers((42, 27, 24)))
    assert has_hidden_tip(make_fingers((38, 24, 22)))


def test_palm_up_is_noticed():
    # fingers up and the index on the left: the back of a right hand, or the palm of a left one
    p = make_hand()
    assert not is_palm_up(p, "Right")
    assert is_palm_up(p, "Left")
    turned = 400 - p  # upside down is still the same side
    assert not is_palm_up(turned, "Right")
    mirrored = p * [-1, 1] + [400, 0]
    assert not is_palm_up(mirrored, "Left")


def test_points_agree_allows_small_changes_only():
    p = make_hand()
    assert points_agree(p, make_hand(length=175))
    assert not points_agree(p, make_hand(width=90))
    assert not points_agree(p, p + 100)  # same size but another place (a reflection)


def test_distance_of_the_phone():
    # 4000 x 3000 photo, 10 px per mm: 0.75 * 4000 / 10 = 300 mm away
    points = np.full((21, 2), 1500.0)
    straight = np.diag([0.1, 0.1, 1.0])
    assert abs(camera_distance(points, straight, (3000, 4000, 3)) - 300) < 1
    # half the size in the photo, twice as far
    assert abs(camera_distance(points, np.diag([0.2, 0.2, 1.0]), (3000, 4000, 3)) - 600) < 1


def test_height_correction_is_bigger_from_closer():
    assert abs(height_correction(500) - 0.976) < 1e-9
    assert height_correction(250) < height_correction(500) < height_correction(1000) < 1
    # a cropped photo looks very close, that shouldn't shrink the hand any further
    assert height_correction(50) == height_correction(200)


def test_hand_that_does_not_fit_the_height():
    assert off_from_height(153, 1400) is None
    # a child's hand measured with the wrong card
    assert abs(off_from_height(1.3 * 0.109 * 1400, 1400) - 0.3) < 1e-9
    assert off_from_height(0.7 * 0.109 * 1700, 1700) < 0


def test_the_likely_size_is_wider_for_the_palm():
    assert np.allclose(likely_range(100, "length"), (93, 107))
    assert np.allclose(likely_range(100, "palm"), (91, 109))
