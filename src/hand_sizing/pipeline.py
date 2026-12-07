# one photo in -> measurements + annotated image out
# (the command line tool and the web demo both use this)

from dataclasses import dataclass

import numpy as np

from .a4 import detect_reference, image_to_mm_transform, pixels_to_mm
from .hand import detect_hand
from .measure import measure_hand, scaling_percent
from .outline import palm_edges
from .report import annotate


class MeasureError(Exception):
    """The photo can't be measured (no reference or no hand found)."""


@dataclass
class PhotoResult:
    handedness: str
    hand_length_mm: float
    knuckle_width_mm: float
    palm_width_mm: float | None
    scale_percent: float | None
    annotated: np.ndarray  # BGR image


def measure_photo(image: np.ndarray, ref_size: tuple[float, float], design_width: float | None = None) -> PhotoResult:
    # a card is small in the photo, so accept smaller shapes for it
    min_area = 0.05 if ref_size[1] >= 200 else 0.003

    corners = detect_reference(image, ref_size, min_area_ratio=min_area)
    if corners is None:
        raise MeasureError("reference not found")

    hand = detect_hand(image)
    if hand is None:
        raise MeasureError("no hand found")

    transform = image_to_mm_transform(corners, ref_size)
    m = measure_hand(pixels_to_mm(hand.landmarks_px, transform))

    edges = palm_edges(image, hand.landmarks_px)
    palm_mm = None
    if edges is not None:
        e = pixels_to_mm(np.array(edges), transform)
        palm_mm = float(np.linalg.norm(e[0] - e[1]))

    # scale from the skin width when we have it (that's what the device has to fit)
    width_for_scale = palm_mm if palm_mm is not None else m.knuckle_width_mm
    scale = scaling_percent(width_for_scale, design_width) if design_width else None

    return PhotoResult(
        handedness=hand.handedness,
        hand_length_mm=m.hand_length_mm,
        knuckle_width_mm=m.knuckle_width_mm,
        palm_width_mm=palm_mm,
        scale_percent=scale,
        annotated=annotate(image, corners, hand, m, scale, edges, palm_mm),
    )
