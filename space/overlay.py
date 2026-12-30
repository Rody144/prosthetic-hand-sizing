# the printed palm drawn over the real-size photo, to see if the hand fits inside

import json
from pathlib import Path

import cv2
import numpy as np

SHAPE = json.loads(Path(__file__).with_name("phoenix_palm.json").read_text(encoding="utf-8"))
OUTSIDE, INSIDE = (0, 120, 255), (255, 90, 0)  # orange and blue, in BGR


def limb_size(points: list) -> tuple[float, float]:
    # points: the thumb side of the wrist, its other side, the end of the palm.
    # The width of the wrist and how far the palm goes past it, like the points, in mm
    thumb, other, end = np.asarray(points, float)
    across = (thumb - other) / np.linalg.norm(thumb - other)
    x, y = end - (thumb + other) / 2
    return float(np.linalg.norm(thumb - other)), float(abs(x * across[1] - y * across[0]))


def place_palm(points: list, percent: float) -> dict:
    # the hinge goes in the middle of the wrist. The clicks say where the thumb and the fingers go,
    # so it works for both hands, and for a photo from any side
    thumb, other, end = np.asarray(points, float)
    middle = (thumb + other) / 2
    across = (thumb - other) / np.linalg.norm(thumb - other)
    up = np.array([across[1], -across[0]])
    if up @ (end - middle) < 0:
        up = -up
    return {k: middle + percent / 100 * np.array(SHAPE[k]) @ np.array([across, up]) for k in ("outside", "inside")}


def inside_length(percent: float) -> float:
    return max(y for _, y in SHAPE["inside"]) * percent / 100


def draw_palm(photo: np.ndarray, points: list, percent: float, px_per_mm: float) -> np.ndarray:
    out = photo.copy()
    thick = max(2, round(0.7 * px_per_mm))
    if len(points) == 3:
        lines = {k: np.round(v * px_per_mm).astype(np.int32) for k, v in place_palm(points, percent).items()}
        tinted = out.copy()
        cv2.fillPoly(tinted, [lines["outside"]], OUTSIDE)
        cv2.fillPoly(tinted, [lines["inside"]], (255, 255, 255))
        out = cv2.addWeighted(out, 0.75, tinted, 0.25, 0)
        for k, colour in (("outside", OUTSIDE), ("inside", INSIDE)):
            cv2.polylines(out, [lines[k]], k == "outside", (255, 255, 255), 2 * thick, cv2.LINE_AA)
            cv2.polylines(out, [lines[k]], k == "outside", colour, thick, cv2.LINE_AA)
    for p in points:
        cv2.circle(out, tuple(int(round(v * px_per_mm)) for v in p), round(1.8 * px_per_mm), (0, 0, 255), thick)
    return out
