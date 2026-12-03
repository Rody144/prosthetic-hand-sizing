import cv2
import numpy as np
import pytest

from hand_sizing.a4 import detect_a4, image_to_mm_transform, parse_reference, pixels_to_mm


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


def test_parse_reference():
    assert parse_reference("A4") == (210.0, 297.0)
    assert parse_reference("210x148") == (148.0, 210.0)
    with pytest.raises(ValueError):
        parse_reference("banana")


def test_no_sheet_returns_none():
    img = np.full((800, 800, 3), 60, np.uint8)
    assert detect_a4(img) is None
