# the printed palm drawn over the real-size photo, to see if the hand fits inside

import json
from pathlib import Path

import cv2
import numpy as np

SHAPE = json.loads(Path(__file__).with_name("phoenix_palm.json").read_text(encoding="utf-8"))
OUTSIDE, INSIDE = (0, 120, 255), (255, 90, 0)  # orange and blue, in BGR


def place_palm(wrist: list, percent: float, thumb: str) -> dict:
    # wrist: its two sides in the photo (mm). The hinge goes in the middle, the fingers to the top
    a, b = sorted(np.asarray(wrist, float).tolist())
    middle, across = np.mean([a, b], axis=0), np.subtract(b, a)
    across = across / np.linalg.norm(across)
    up = np.array([across[1], -across[0]])
    side = -1 if thumb == "left" else 1
    size = percent / 100
    return {k: middle + size * (np.outer(np.array(SHAPE[k])[:, 0] * side, across) + np.outer(np.array(SHAPE[k])[:, 1], up))
            for k in ("outside", "inside")}


def draw_palm(photo: np.ndarray, wrist: list, percent: float, thumb: str, px_per_mm: float) -> np.ndarray:
    out = photo.copy()
    thick = max(2, round(0.7 * px_per_mm))
    if len(wrist) == 2:
        lines = {k: np.round(v * px_per_mm).astype(np.int32) for k, v in place_palm(wrist, percent, thumb).items()}
        tinted = out.copy()
        cv2.fillPoly(tinted, [lines["outside"]], OUTSIDE)
        cv2.fillPoly(tinted, [lines["inside"]], (255, 255, 255))
        out = cv2.addWeighted(out, 0.75, tinted, 0.25, 0)
        for k, colour in (("outside", OUTSIDE), ("inside", INSIDE)):
            cv2.polylines(out, [lines[k]], k == "outside", (255, 255, 255), 2 * thick, cv2.LINE_AA)
            cv2.polylines(out, [lines[k]], k == "outside", colour, thick, cv2.LINE_AA)
    for p in wrist:
        cv2.circle(out, tuple(int(round(v * px_per_mm)) for v in p), round(1.8 * px_per_mm), (0, 0, 255), thick)
    return out
