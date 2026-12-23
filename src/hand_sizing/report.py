import csv
from pathlib import Path

import cv2
import numpy as np

from .hand import HandDetection
from .measure import INDEX_MCP, PINKY_MCP, WRIST, HandMeasurements, fingertip

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20),
]


def _pt(p: np.ndarray) -> tuple[int, int]:
    return int(round(p[0])), int(round(p[1]))


def blur_reference(image: np.ndarray, corners: np.ndarray) -> np.ndarray:
    # blur whatever is printed on the reference (ID cards have names, schools...)
    out = image.copy()
    mask = np.zeros(image.shape[:2], np.uint8)
    cv2.fillConvexPoly(mask, corners.astype(np.int32), 255)
    mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))
    k = max(31, (image.shape[1] // 20) | 1)
    blurred = cv2.GaussianBlur(cv2.GaussianBlur(image, (k, k), 0), (k, k), 0)
    out[mask > 0] = blurred[mask > 0]
    return out


def annotate(
    image: np.ndarray,
    corners: np.ndarray,
    hand: HandDetection,
    m: HandMeasurements,
    scale_pct: float | None,
    palm_line_px: tuple[np.ndarray, np.ndarray],
    palm_width_mm: float,
    problems: list[str],
) -> np.ndarray:
    out = blur_reference(image, corners)
    thick = max(2, image.shape[1] // 500)
    font = max(0.6, image.shape[1] / 1600)

    cv2.polylines(out, [corners.astype(np.int32)], True, (0, 200, 0), thick)

    lm = hand.landmarks_px
    for a, b in HAND_CONNECTIONS:
        cv2.line(out, _pt(lm[a]), _pt(lm[b]), (255, 255, 255), thick)
    for p in lm:
        cv2.circle(out, _pt(p), thick * 2, (0, 0, 255), -1)

    cv2.line(out, _pt(lm[WRIST]), _pt(fingertip(lm)), (255, 140, 0), thick * 2)
    # palm width first, the knuckle line sits on top of it
    cv2.line(out, _pt(palm_line_px[0]), _pt(palm_line_px[1]), (0, 230, 255), thick * 2)
    cv2.line(out, _pt(lm[INDEX_MCP]), _pt(lm[PINKY_MCP]), (255, 0, 200), thick * 2)

    lines = [
        f"Hand length: {m.hand_length_mm:.1f} mm",
        f"Knuckle width (joint centres): {m.knuckle_width_mm:.1f} mm",
        f"Palm width (skin): {palm_width_mm:.1f} mm",
    ]
    if scale_pct is not None:
        lines.append(f"Suggested print scale: {scale_pct:.0f}%")

    y = int(40 * font)
    for text in lines:
        cv2.putText(out, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, font, (0, 0, 0), thick * 3)
        cv2.putText(out, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, font, (255, 255, 255), thick)
        y += int(45 * font)
    if problems:
        text = "CHECK THIS RESULT - retake the photo"
        cv2.putText(out, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, font, (255, 255, 255), thick * 3)
        cv2.putText(out, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, font, (0, 0, 255), thick)
    return out


def append_csv(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(row))
        if new_file:
            writer.writeheader()
        writer.writerow(row)
