# signs that a measurement can't be trusted (the photo should be retaken)

import numpy as np

from .a4 import pixels_to_mm
from .hand import detect_hand
from .measure import INDEX_MCP, MIDDLE_MCP, PINKY_MCP, RING_MCP, WRIST, measure_hand
from .rectangles import FOCAL

# The limits come from 219 good hand photos (110 adults, zenodo.org/records/17487):
# measuring a mirrored or upside-down copy never moved a result by more than 6%,
# and knuckle width / hand length stayed between 0.31 and 0.39.
MAX_CHANGE = 0.10
WIDTH_TO_LENGTH = (0.29, 0.42)
# When the end of the middle finger is hidden, MediaPipe squeezes the fingertip point back
# to the part it can see, so the last part of the finger looks too short next to the other two.
# In good photos it's about 0.58 of them, and hardly ever under this
# (4 of 335 good photos, tested in December 2026).
MIN_FINGER_END = 0.52
# With the palm up the end looks longer, so that limit misses most of them. But the middle finger is longer
# than the two next to it (about 1.1 times), and hardly ever under this when nothing covers it.
MIN_MIDDLE_TO_NEIGHBOURS = 1.03
MAX_OUTSIDE = 0.03  # part of the photo's width/height
# The hand is thicker than the card, so it's closer to the phone and looks bigger in the photo.
# 716 adults were measured with a ruler and on a photo (BHaM, doi.org/10.1038/s41597-026-06939-4),
# and the difference fits edges about this high above the table (13 mm for the length, 11 for the width).
HAND_EDGE_MM = 12
# closer than this it's more likely a cropped photo, so don't correct any further
CLOSEST_MM = 200
# from closer than this the correction gets big, so better take the photo again
TOO_CLOSE_MM = 400
# A hand is about 10.9% of the person's height, from 3 years old to adults
# (3,700 children, Snyder 1977, and 6,000 adults, ANSUR II). 98% of them are within 11% of that.
HAND_PER_HEIGHT = 0.109
MAX_FROM_HEIGHT = 0.15
# how far a ruler was from the tool: 31 of 39 adults were within this (BHaM photos)
LIKELY_OFF = {"length": 0.07, "palm": 0.09}

UNSTABLE = "the hand points aren't stable, the tool may be looking at the wrong thing"
ODD_SHAPE = "the hand's proportions look wrong"
HIDDEN_TIP = "the end of the middle finger may be covered or bent"
CUT_OFF = "part of the hand is outside the photo"
UNSURE_CARD = "it isn't clear which shape is the card or paper"


def camera_distance(points: np.ndarray, transform: np.ndarray, photo_shape: tuple[int, ...]) -> float:
    # about how far the phone was from the table, in mm. Zoomed in or cropped photos look closer than they were
    middle = points[[WRIST, INDEX_MCP, PINKY_MCP]].mean(axis=0)
    here, right, down = pixels_to_mm([middle, middle + (10, 0), middle + (0, 10)], transform)
    mm_per_px = np.linalg.svd(np.array([right - here, down - here]) / 10, compute_uv=False).min()
    return float(FOCAL * max(photo_shape[:2]) * mm_per_px)


def likely_range(mm: float, part: str) -> tuple[float, float]:
    # the real size was in this range for about 8 of 10 people
    off = LIKELY_OFF[part]
    return mm * (1 - off), mm * (1 + off)


def off_from_height(hand_length_mm: float, person_mm: float) -> float | None:
    # 0.3 = the hand is 30% longer than usual for this person's height. None if the difference is normal
    off = hand_length_mm / (HAND_PER_HEIGHT * person_mm) - 1
    return off if abs(off) > MAX_FROM_HEIGHT else None


def height_correction(distance_mm: float) -> float:
    # multiply a length on the hand by this, 0.976 from 50 cm
    return 1 - HAND_EDGE_MM / max(distance_mm, CLOSEST_MM)


def points_agree(a: np.ndarray, b: np.ndarray) -> bool:
    # same length, same width, and in the same place
    m, n = measure_hand(a), measure_hand(b)
    same_length = abs(n.hand_length_mm / m.hand_length_mm - 1) <= MAX_CHANGE
    same_width = abs(n.knuckle_width_mm / m.knuckle_width_mm - 1) <= MAX_CHANGE
    moved = np.linalg.norm(np.mean(a, axis=0) - np.mean(b, axis=0))
    return bool(same_length and same_width and moved <= MAX_CHANGE * m.hand_length_mm)


def is_cut_off(points_px: np.ndarray, width: int, height: int) -> bool:
    # MediaPipe guesses the points it can't see, so they land outside the photo
    p = np.asarray(points_px) / [width, height]
    return bool(p.min() < -MAX_OUTSIDE or p.max() > 1 + MAX_OUTSIDE)


def has_odd_shape(points_mm: np.ndarray) -> bool:
    m = measure_hand(points_mm)
    low, high = WIDTH_TO_LENGTH
    return not low <= m.knuckle_width_mm / m.hand_length_mm <= high


def has_hidden_tip(points_mm: np.ndarray) -> bool:
    p = np.asarray(points_mm, dtype=np.float64)
    # the three parts of each finger, from the knuckle to the tip
    index, middle, ring = (np.linalg.norm(np.diff(p[k : k + 4], axis=0), axis=1) for k in (INDEX_MCP, MIDDLE_MCP, RING_MCP))
    short_end = middle[2] < MIN_FINGER_END * np.sqrt(middle[0] * middle[1])
    short_finger = middle.sum() < MIN_MIDDLE_TO_NEIGHBOURS * np.sqrt(index.sum() * ring.sum())
    return bool(short_end or short_finger)


def is_palm_up(points: np.ndarray, handedness: str) -> bool:
    # going from the index finger to the little one turns one way on the back of a hand and the other way on its palm.
    # A mirrored photo still works, because MediaPipe then sees the other hand.
    p = np.asarray(points, dtype=np.float64)
    (ax, ay), (bx, by) = p[INDEX_MCP] - p[WRIST], p[PINKY_MCP] - p[WRIST]
    return bool((ax * by - ay * bx > 0) == (handedness == "Left"))


def is_stable(image: np.ndarray, points_px: np.ndarray) -> bool:
    # find the hand again in a mirrored and an upside-down copy
    h, w = image.shape[:2]
    for flip_y in (False, True):
        copy = image[::-1, ::-1] if flip_y else image[:, ::-1]
        again = detect_hand(np.ascontiguousarray(copy))
        if again is None:
            return False
        p = again.landmarks_px.copy()
        p[:, 0] = w - 1 - p[:, 0]
        if flip_y:
            p[:, 1] = h - 1 - p[:, 1]
        if not points_agree(points_px, p):
            return False
    return True


def find_problems(image: np.ndarray, points_px: np.ndarray, points_mm: np.ndarray) -> list[str]:
    h, w = image.shape[:2]
    problems = []
    if is_cut_off(points_px, w, h):
        problems.append(CUT_OFF)
    if has_odd_shape(points_mm):
        problems.append(ODD_SHAPE)
    if has_hidden_tip(points_mm):
        problems.append(HIDDEN_TIP)
    if not is_stable(image, points_px):
        problems.append(UNSTABLE)
    return problems
