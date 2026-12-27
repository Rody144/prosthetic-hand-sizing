import cv2
import numpy as np
import pytest

from hand_sizing.a4 import (
    REFERENCES,
    can_be_corners,
    corners_from_marks,
    detect_a4,
    detect_reference,
    find_reference,
    image_to_mm_transform,
    order_corners,
    parse_reference,
    pixels_to_mm,
)
from hand_sizing.rectangles import side_consistency


def synthetic_photo(angle_deg: float = 0.0, landscape: bool = False) -> np.ndarray:
    """Dark table with a white A4 sheet drawn at 3 px/mm, optionally rotated."""
    img = np.full((1600, 1600, 3), 60, np.uint8)
    w, h = (297, 210) if landscape else (210, 297)
    rect = ((800, 800), (w * 3, h * 3), angle_deg)
    box = cv2.boxPoints(rect).astype(np.int32)
    cv2.fillConvexPoly(img, box, (245, 245, 245))
    return img


@pytest.mark.parametrize("angle", [0, 12, -20])
@pytest.mark.parametrize("landscape", [False, True])
def test_a4_edges_measure_true_size(angle, landscape):
    img = synthetic_photo(angle, landscape)
    corners = detect_a4(img)
    assert corners is not None

    transform = image_to_mm_transform(corners)
    mm = pixels_to_mm(corners, transform)
    sides = sorted(
        [np.linalg.norm(mm[1] - mm[0]), np.linalg.norm(mm[3] - mm[0])]
    )
    assert sides[0] == pytest.approx(210, abs=1.5)
    assert sides[1] == pytest.approx(297, abs=1.5)


@pytest.mark.parametrize("angle", [0, 25])
def test_card_reference_measures_other_points(angle):
    # card at 3 px/mm, plus two dots 150 mm apart on the same table
    img = np.full((1600, 1600, 3), 60, np.uint8)
    box = cv2.boxPoints(((1200, 400), (85.6 * 3, 53.98 * 3), angle)).astype(np.int32)
    cv2.fillConvexPoly(img, box, (245, 245, 245))
    a, b = np.array([300, 1200]), np.array([300 + 450, 1200])

    corners = detect_a4(img, min_area_ratio=0.003)
    assert corners is not None
    transform = image_to_mm_transform(corners, parse_reference("card"))
    mm = pixels_to_mm(np.array([a, b]), transform)
    assert np.linalg.norm(mm[1] - mm[0]) == pytest.approx(150, rel=0.03)


@pytest.mark.parametrize("angle", [0, 30, 45, 70])
def test_rounded_card_gives_the_true_corners(angle):
    # a real card has 3.18 mm round corners, drawn at 3 px/mm
    r, w, h = 3.18 * 3, 85.6 * 3, 53.98 * 3
    turn = cv2.getRotationMatrix2D((0, 0), angle, 1)[:, :2]
    corners = np.array([[-w, -h], [w, -h], [w, h], [-w, h]]) / 2
    outline = []
    for i, (x, y) in enumerate(corners):
        for a in np.radians(np.linspace(180, 270, 10) + 90 * i):
            outline.append([x - np.sign(x) * r + r * np.cos(a), y - np.sign(y) * r + r * np.sin(a)])
    img = np.full((800, 800, 3), 200, np.uint8)
    cv2.fillPoly(img, [np.int32(np.array(outline) @ turn.T + 400)], (110, 50, 110), cv2.LINE_AA)

    found = detect_reference(img, parse_reference("card"), min_area_ratio=0.003)
    for corner in corners @ turn.T + 400:
        assert np.linalg.norm(found - corner, axis=1).min() < 2.5  # the rough corners were 7 px off


@pytest.mark.parametrize("tilt", [0, 30, 50])
def test_card_is_found_from_a_tilted_phone(tilt):
    # look at the table from the side: the card gets squashed and its sides aren't parallel
    f, away = 0.75 * 1600, 330.0  # focal length in px, distance in mm
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    camera = np.array([[f, 0, 600], [0, f, 800], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c, 0], [0, s, away]])
    turn = cv2.getRotationMatrix2D((0, 0), 20, 1)[:, :2]
    card = np.array([[-42.8, -27], [42.8, -27], [42.8, 27], [-42.8, 27]]) @ turn.T
    corners = cv2.perspectiveTransform(card[None].astype(np.float32), camera)[0]
    img = np.full((1600, 1200, 3), 200, np.uint8)
    cv2.fillConvexPoly(img, np.int32(corners.round()), (110, 50, 110), cv2.LINE_AA)

    found = detect_reference(img, parse_reference("card"), min_area_ratio=0.003)
    assert found is not None
    for corner in corners:
        assert np.linalg.norm(found - corner, axis=1).min() < 3


def test_long_side_is_known_from_the_side():
    # tilted 60 degrees sideways, the long side of the card looks like the short one
    f, c, s = 0.75 * 1600, 0.5, np.sqrt(0.75)
    camera = np.array([[f, 0, 600], [0, f, 800], [0, 0, 1]]) @ np.array([[c, 0, 0], [0, 1, 0], [s, 0, 330]])
    see = lambda points: cv2.perspectiveTransform(np.float32([points]), camera)[0]
    corners = see([[-42.8, -27], [42.8, -27], [42.8, 27], [-42.8, 27]])
    assert np.linalg.norm(corners[1] - corners[0]) < np.linalg.norm(corners[3] - corners[0])

    transform = image_to_mm_transform(corners, parse_reference("card"), (1600, 1200))
    mm = pixels_to_mm(see([[-50, 60], [50, 60]]), transform)
    assert np.linalg.norm(mm[1] - mm[0]) == pytest.approx(100, rel=0.02)


@pytest.mark.parametrize("cards", [1, 2])
def test_two_cards_are_not_a_clear_card(cards):
    img = np.full((1600, 1600, 3), 60, np.uint8)
    for x in (400, 1100)[:cards]:
        cv2.fillConvexPoly(img, np.int32(cv2.boxPoints(((x, 500), (257, 162), 10))), (245, 245, 245))
    corners, sure = find_reference(img, parse_reference("card"), min_area_ratio=0.003)
    assert corners is not None
    assert sure == (cards == 1)


def test_order_corners_never_repeats_one():
    diamond = np.array([[100, 0], [200, 100], [100, 200], [0, 100]])
    assert len(np.unique(order_corners(diamond), axis=0)) == 4


def test_parse_reference():
    assert parse_reference("A4") == (210.0, 297.0)
    assert parse_reference("210x148") == (148.0, 210.0)
    with pytest.raises(ValueError):
        parse_reference("banana")


def test_no_sheet_returns_none():
    img = np.full((800, 800, 3), 60, np.uint8)
    assert detect_a4(img) is None


def id_card_photo():
    # a purple ID card with a white band and a portrait, 3 px/mm, near a 180 mm hand
    img = np.full((900, 1200, 3), (150, 170, 190), np.uint8)
    card = np.full((162, 257, 3), (110, 50, 110), np.uint8)
    card[:36] = (235, 230, 235)
    card[48:138, 174:240] = (90, 120, 160)
    img[600:762, 100:357] = card
    hand = np.zeros((21, 2), np.float32) + (800, 400)
    hand[0], hand[12] = (800, 700), (800, 160)
    return img, hand


def test_photo_printed_on_the_card_is_not_the_card():
    img, hand = id_card_photo()
    found = detect_reference(img, parse_reference("card"), 0.003, hand)
    assert found is not None
    assert np.abs(found - [[100, 600], [357, 600], [357, 762], [100, 762]]).max() < 2.5


def test_card_of_impossible_size_is_ignored():
    # the same card, but the hand would have to be half a metre long
    img, hand = id_card_photo()
    hand[0], hand[12] = (800, 890), (800, -700)
    assert detect_reference(img, parse_reference("card"), 0.003, hand) is None


def test_white_card_on_a_white_table():
    img = np.full((900, 1200, 3), 226, np.uint8)
    img[600:762, 100:357] = 238
    _, hand = id_card_photo()
    found = detect_reference(img, parse_reference("card"), 0.003, hand)
    assert found is not None
    assert np.abs(found - [[100, 600], [357, 600], [357, 762], [100, 762]]).max() < 2.5


def test_clicks_near_the_corners_find_the_card():
    # a white card on grey, turned and seen a little from the side
    card = np.float32([[300, 260], [760, 330], [700, 640], [250, 540]])
    photo = np.full((900, 1100, 3), 120, np.uint8)
    cv2.fillConvexPoly(photo, card.astype(np.int32), (235, 235, 235), cv2.LINE_AA)
    clicks = card + [[14, -10], [-12, 9], [10, 13], [-9, -12]]
    found = corners_from_marks(photo, clicks[[2, 0, 3, 1]], REFERENCES["card"])  # in any order
    assert np.abs(found - order_corners(card)).max() < 2


def test_four_clicks_have_to_make_a_card():
    assert can_be_corners(np.array([[0, 0], [860, 0], [860, 540], [0, 540]]))
    assert not can_be_corners(np.array([[0, 0], [860, 0], [860, 5], [0, 540]]))  # two in one place
    assert not can_be_corners(np.array([[0, 0], [860, 0], [200, 150], [0, 540]]))  # a dent


def test_a_side_of_text_is_not_like_the_side_of_a_card():
    photo = np.full((400, 500, 3), 120, np.uint8)
    corners = np.array([[100, 100], [360, 100], [360, 264], [100, 264]], np.float32)
    cv2.fillConvexPoly(photo, corners.astype(np.int32), (230, 230, 230))
    assert side_consistency(photo.astype(np.float32), corners) > 0.95

    # black and white squares that end where the sides are
    y, x = np.indices((400, 500))
    squares = np.where(((x - 100) // 10 + (y - 100) // 10) % 2, 250, 10).astype(np.float32)
    cloth = np.repeat(squares[..., None], 3, axis=2)
    assert side_consistency(cloth, corners) < 0.5
