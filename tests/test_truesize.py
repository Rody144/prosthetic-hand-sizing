import cv2
import numpy as np

from hand_sizing.a4 import REFERENCES, image_to_mm_transform
from hand_sizing.truesize import PX_PER_MM, STRIP_MM, save_true_size, true_size_photo


def tilted_table():
    # a 400 x 300 mm table with a card and a 60 x 40 mm black block far from it, seen from the side
    table = np.full((1200, 1600, 3), 200, np.uint8)
    card = np.float32([[80, 100], [80 + 85.6 * 4, 100], [80 + 85.6 * 4, 100 + 54 * 4], [80, 100 + 54 * 4]])
    cv2.fillConvexPoly(table, card.astype(np.int32), (180, 60, 60))
    table[800:960, 1200:1440] = 0
    view = cv2.getPerspectiveTransform(
        np.float32([[0, 0], [1600, 0], [1600, 1200], [0, 1200]]),
        np.float32([[300, 100], [1350, 180], [1550, 1150], [60, 1000]]),
    )
    photo = cv2.warpPerspective(table, view, (1600, 1200), borderValue=(200, 200, 200))
    corners = cv2.perspectiveTransform(card[None], view)[0]
    return photo, corners, image_to_mm_transform(corners, REFERENCES["card"], photo.shape), view


def block_size(flat):
    dark = (flat[: -STRIP_MM * PX_PER_MM].max(2) < 60).astype(np.uint8)
    contour = max(cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    return sorted(s / PX_PER_MM for s in cv2.minAreaRect(contour)[1])


def test_things_on_the_table_get_their_real_size():
    photo, corners, transform, _ = tilted_table()
    short, long = block_size(true_size_photo(photo, corners, transform))
    assert abs(short - 40) < 0.7 and abs(long - 60) < 0.7


def test_fingers_point_up_and_nothing_is_mirrored():
    photo, corners, transform, view = tilted_table()
    # a hand lying on its side: the wrist on the right, fingers to the left
    hand = np.zeros((21, 2), np.float32) + (900, 1000)
    hand[0], hand[9] = (1100, 1000), (800, 1000)
    hand = cv2.perspectiveTransform(hand[None], view)[0]
    flat = true_size_photo(photo, corners, transform, hand)
    blue = (flat[..., 0].astype(int) - flat[..., 2] > 80).nonzero()
    black = (flat[: -STRIP_MM * PX_PER_MM].max(2) < 60).nonzero()
    # turned a quarter to the right: what was above is now on the right, what was on the right is below
    assert blue[1].mean() > black[1].mean() and black[0].mean() > blue[0].mean()
    short, long = block_size(flat)
    assert abs(short - 40) < 0.7 and abs(long - 60) < 0.7


def test_file_knows_its_real_size(tmp_path):
    save_true_size(tmp_path / "a.jpg", np.full((508, 254, 3), 255, np.uint8))
    data = (tmp_path / "a.jpg").read_bytes()
    assert data[6:10] == b"JFIF"
    assert data[13] == 1 and int.from_bytes(data[14:16], "big") == 254  # dots per inch
    assert cv2.imread(str(tmp_path / "a.jpg")).shape == (508, 254, 3)
