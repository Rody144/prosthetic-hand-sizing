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


def _label(
    image: np.ndarray,
    text: str,
    start: np.ndarray,
    towards: np.ndarray,
    size: float,
    color: tuple[int, int, int],
    other: tuple[np.ndarray, np.ndarray] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    # a white box with a colored edge, right after "start" on the way to "towards"
    face = cv2.FONT_HERSHEY_DUPLEX
    font = max(size, 12) / cv2.getTextSize("8", face, 1, 1)[0][1]
    pen = max(1, round(font * 1.5))
    (w, h), _ = cv2.getTextSize(text, face, font, pen)
    half = np.array([w / 2 + 0.5 * h, h])
    way = (towards - start) / max(float(np.linalg.norm(towards - start)), 1.0)
    center = start + way * (np.abs(way) @ half + 0.4 * h)
    # keep it inside the photo
    last = np.array(image.shape[1::-1]) - half - 1
    center = np.maximum(np.minimum(center, last), half)
    # and off the other box (a hand lying sideways, close to the edge)
    if other is not None and (np.abs(center - other[0]) < half + other[1]).all():
        step = half[1] + other[1][1] + 0.3 * h
        center[1] = other[0][1] + (step if other[0][1] + step <= last[1] else -step)
    a, b = _pt(center - half), _pt(center + half)
    cv2.rectangle(image, a, b, (255, 255, 255), -1)
    cv2.rectangle(image, a, b, color, 2 * pen)
    cv2.putText(image, text, _pt(center + [-w / 2, h / 2]), face, font, (0, 0, 0), pen, cv2.LINE_AA)
    return center, half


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

    # the numbers go next to their lines, so they need no words and can be big enough for a phone
    knuckles = (lm[INDEX_MCP] + lm[PINKY_MCP]) / 2
    size = 0.06 * float(np.linalg.norm(fingertip(lm) - lm[WRIST]))  # px, height of the letters
    palm = _label(out, f"{palm_width_mm:.0f} mm", knuckles, lm[WRIST], size, (0, 230, 255))
    forearm = 2 * lm[WRIST] - knuckles
    _label(out, f"{m.hand_length_mm:.0f} mm", lm[WRIST], forearm, size, (255, 140, 0), palm)

    y = int(40 * font)
    if scale_pct is not None:
        text = f"Suggested print scale: {scale_pct:.0f}%"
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
