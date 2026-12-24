from dataclasses import dataclass

import numpy as np

# MediaPipe landmark numbers
WRIST = 0
INDEX_MCP = 5
MIDDLE_MCP = 9
MIDDLE_DIP = 11
MIDDLE_TIP = 12
RING_MCP = 13
PINKY_MCP = 17

# skin-to-skin palm width / joint-centre width. Median over 220 hand photos
# (110 adults) with widths measured by hand on the same photos: https://zenodo.org/records/17487
PALM_PER_KNUCKLE = 1.38

# MediaPipe puts the fingertip point on the nail. The finger really ends this much
# further on (part of wrist-to-point length, median of the same photos).
TIP_BEYOND_POINT = 0.041


@dataclass
class HandMeasurements:
    hand_length_mm: float  # wrist to the end of the middle finger
    knuckle_width_mm: float  # index MCP to little-finger MCP (joint centres)


def fingertip(landmarks: np.ndarray) -> np.ndarray:
    # the end of the middle finger, not the point on its nail
    p = np.asarray(landmarks, dtype=np.float64)
    direction = p[MIDDLE_TIP] - p[MIDDLE_DIP]
    length = np.linalg.norm(p[MIDDLE_TIP] - p[WRIST])
    return p[MIDDLE_TIP] + direction / max(np.linalg.norm(direction), 1e-9) * TIP_BEYOND_POINT * length


def measure_hand(landmarks_mm: np.ndarray) -> HandMeasurements:
    # note: width is between joint centres, so it's smaller than a tape on the skin
    # (checked against a ruler, see README)
    p =np.asarray(landmarks_mm, dtype=np.float64)
    length = np.linalg.norm(fingertip(p) - p[WRIST])
    width = np.linalg.norm(p[PINKY_MCP] - p[INDEX_MCP])
    return HandMeasurements(hand_length_mm=float(length), knuckle_width_mm=float(width))


def palm_line(landmarks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # stretch the knuckle line both ways so it ends at the skin, not the joint centres
    p = np.asarray(landmarks, dtype=np.float64)
    a, b = p[INDEX_MCP], p[PINKY_MCP]
    mid, half = (a + b) / 2, (a - b) / 2 * PALM_PER_KNUCKLE
    return mid + half, mid - half


def scaling_percent(measured_mm: float, design_base_mm: float) -> float:
    # e-NABLE files are scaled in %, e.g. 115% for a bigger hand
    if design_base_mm <= 0:
        raise ValueError("design_base_mm must be positive")
    return 100.0 * measured_mm / design_base_mm
