# one photo in -> measurements + annotated image out
# (the command line tool and the web demo both use this)

from dataclasses import dataclass

import numpy as np

from .a4 import find_reference, image_to_mm_transform, pixels_to_mm
from .checks import UNSURE_CARD, find_problems
from .hand import detect_hand
from .measure import measure_hand, palm_line, scaling_percent
from .report import annotate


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
    annotated: np.ndarray  # BGR image


def measure_photo(image: np.ndarray, ref_size: tuple[float, float], design_width: float | None = None) -> PhotoResult:
    # a card is small in the photo, so accept smaller shapes for it
    min_area = 0.05 if ref_size[1] >= 200 else 0.003

    hand = detect_hand(image)
    if hand is None:
        raise MeasureError("no hand found")

    # the hand tells how big the card should look
    corners, sure = find_reference(image, ref_size, min_area, hand.landmarks_px)
    if corners is None:
        raise MeasureError("reference not found")

    transform = image_to_mm_transform(corners, ref_size, image.shape)
    points_mm = pixels_to_mm(hand.landmarks_px, transform)
    m = measure_hand(points_mm)

    a, b = palm_line(points_mm)
    palm_mm = float(np.linalg.norm(a - b))

    # scale from the skin width (that's what the device has to fit)
    scale = scaling_percent(palm_mm, design_width) if design_width else None

    problems = find_problems(image, hand.landmarks_px, points_mm)
    if not sure:
        problems.append(UNSURE_CARD)

    return PhotoResult(
        handedness=hand.handedness,
        hand_length_mm=m.hand_length_mm,
        knuckle_width_mm=m.knuckle_width_mm,
        palm_width_mm=palm_mm,
        scale_percent=scale,
        problems=problems,
        annotated=annotate(image, corners, hand, m, scale, palm_line(hand.landmarks_px), palm_mm, problems),
    )
