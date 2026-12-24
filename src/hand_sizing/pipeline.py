# one photo in -> measurements + annotated image out
# (the command line tool and the web demo both use this)

from dataclasses import dataclass, replace

import numpy as np

from .a4 import HAND_LENGTH_MM, corners_from_marks, find_reference, image_to_mm_transform, pixels_to_mm
from .checks import TOO_CLOSE_MM, UNSURE_CARD, camera_distance, find_problems, height_correction, is_palm_up
from .hand import detect_hand
from .measure import MIDDLE_TIP, WRIST, measure_hand, palm_line, scaling_percent
from .report import annotate
from .truesize import true_size_photo


class MeasureError(Exception):
    """The photo can't be measured (no reference or no hand found)."""


@dataclass
class PhotoResult:
    handedness: str
    hand_length_mm: float
    knuckle_width_mm: float
    palm_width_mm: float
    scale_percent: float | None
    problems: list[str]  # why this result may be wrong (empty = looks fine)
    palm_up: bool  # everything was tested on the back of the hand, the palm side looks narrower
    distance_mm: float  # about how far the phone was
    too_close: bool  # the phone was so close that the correction for it is big
    annotated: np.ndarray  # BGR image
    true_size: np.ndarray | None  # from above, 10 px = 1 mm. None if the card isn't clear


def _min_area(ref_size: tuple[float, float]) -> float:
    # a card is small in the photo, so accept smaller shapes for it
    return 0.05 if ref_size[1] >= 200 else 0.003


def flatten_photo(image: np.ndarray, ref_size: tuple[float, float], marked: np.ndarray | None = None) -> np.ndarray | None:
    """The true-size photo when there is no whole hand to measure, like the hand that needs the device."""
    if marked is not None:
        corners, sure = corners_from_marks(image, marked, ref_size), True
    else:
        corners, sure = find_reference(image, ref_size, _min_area(ref_size))
    if not sure:
        return None
    return true_size_photo(image, corners, image_to_mm_transform(corners, ref_size, image.shape))


def measure_photo(
    image: np.ndarray, ref_size: tuple[float, float], design_width: float | None = None, marked: np.ndarray | None = None
) -> PhotoResult:
    # marked: the 4 corners of the card or paper (px), when someone pointed at them
    hand = detect_hand(image)
    if hand is None:
        raise MeasureError("no hand found")

    # the hand tells how big the card should look
    if marked is not None:
        corners, sure = corners_from_marks(image, marked, ref_size), True
    else:
        corners, sure = find_reference(image, ref_size, _min_area(ref_size), hand.landmarks_px)
    if corners is None:
        raise MeasureError("reference not found")

    transform = image_to_mm_transform(corners, ref_size, image.shape)
    points_mm = pixels_to_mm(hand.landmarks_px, transform)
    m = measure_hand(points_mm)
    if marked is not None:
        # a hand can't be this small or big, so it wasn't the card that got marked
        sure = HAND_LENGTH_MM[0] <= np.linalg.norm(points_mm[MIDDLE_TIP] - points_mm[WRIST]) <= HAND_LENGTH_MM[1]

    # the hand is higher than the card, so it looks bigger than it is
    distance = camera_distance(hand.landmarks_px, transform, image.shape)
    f = height_correction(distance)
    m = replace(m, hand_length_mm=m.hand_length_mm * f, knuckle_width_mm=m.knuckle_width_mm * f)
    a, b = palm_line(points_mm)
    palm_mm = float(np.linalg.norm(a - b)) * f

    # scale from the skin width (that's what the device has to fit)
    scale = scaling_percent(palm_mm, design_width) if design_width else None

    problems = find_problems(image, hand.landmarks_px, points_mm)
    # don't trust the hand points for the flat photo if they look wrong (it can be a hand without fingers)
    flat = true_size_photo(image, corners, transform, None if problems else hand.landmarks_px) if sure else None
    if not sure:
        problems.append(UNSURE_CARD)

    return PhotoResult(
        handedness=hand.handedness,
        hand_length_mm=m.hand_length_mm,
        knuckle_width_mm=m.knuckle_width_mm,
        palm_width_mm=palm_mm,
        scale_percent=scale,
        problems=problems,
        palm_up=is_palm_up(hand.landmarks_px, hand.handedness),
        distance_mm=distance,
        too_close=sure and distance < TOO_CLOSE_MM,
        annotated=annotate(image, corners, hand, m, scale, palm_line(hand.landmarks_px), palm_mm, problems),
        true_size=flat,
    )
