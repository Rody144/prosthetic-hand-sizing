from dataclasses import dataclass

import numpy as np

# MediaPipe landmark numbers
WRIST = 0
INDEX_MCP = 5
MIDDLE_TIP = 12
PINKY_MCP = 17


@dataclass
class HandMeasurements:
    hand_length_mm: float  # wrist crease to middle fingertip
    knuckle_width_mm: float  # index MCP to little-finger MCP (joint centres)


def measure_hand(landmarks_mm: np.ndarray) -> HandMeasurements:
    # note: width is between joint centres, so it's smaller than a tape on the skin
    # (checked against a ruler, see README)
    p =np.asarray(landmarks_mm, dtype=np.float64)
    length = np.linalg.norm(p[MIDDLE_TIP] - p[WRIST])
    width = np.linalg.norm(p[PINKY_MCP] - p[INDEX_MCP])
    return HandMeasurements(hand_length_mm=float(length), knuckle_width_mm=float(width))


def scaling_percent(measured_mm: float, design_base_mm: float) -> float:
    # e-NABLE files are scaled in %, e.g. 115% for a bigger hand
    if design_base_mm <= 0:
        raise ValueError("design_base_mm must be positive")
    return 100.0 * measured_mm / design_base_mm
