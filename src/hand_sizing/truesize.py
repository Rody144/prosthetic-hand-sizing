# the photo seen straight from above, at its real size (10 pixels = 1 mm), so a
# design can be laid over it in Blender or Fusion, or it can be printed at 100%

import struct
from pathlib import Path

import cv2
import numpy as np

from .a4 import pixels_to_mm
from .measure import MIDDLE_MCP, WRIST
from .report import blur_reference

PX_PER_MM = 10  # exactly 254 dpi
# how much to keep around the hand and card: left, top, right, bottom (the forearm)
HAND_MM = (30, 30, 30, 200)
NO_HAND_MM = (250, 250, 250, 250)
STRIP_MM = 14  # the ruler at the bottom


def true_size_photo(
    image: np.ndarray, corners: np.ndarray, transform: np.ndarray, hand_px: np.ndarray | None = None
) -> np.ndarray:
    h, w = image.shape[:2]
    # turn it so the fingers point up. No hand: the top of the photo stays on top
    if hand_px is None:
        middle = corners.mean(0)
        up = pixels_to_mm([middle, middle - (0, h / 100)], transform)
        keep, (left, top, right, bottom) = corners, NO_HAND_MM
    else:
        up = pixels_to_mm(hand_px[[WRIST, MIDDLE_MCP]], transform)
        keep, (left, top, right, bottom) = np.vstack([corners, hand_px]), HAND_MM
    x, y = (up[1] - up[0]) / np.linalg.norm(up[1] - up[0])
    transform = np.array([[-y, x, 0], [-x, -y, 0], [0, 0, 1.0]]) @ transform

    keep = pixels_to_mm(keep, transform)
    lo, hi = keep.min(0) - (left, top), keep.max(0) + (right, bottom)

    # leave out what the photo doesn't show. Points past the horizon of a tilted photo are no use
    grid = np.stack(np.meshgrid(np.linspace(0, w, 60), np.linspace(0, h, 60)), -1).reshape(-1, 2)
    depth = grid @ transform[2, :2] + transform[2, 2]
    side = np.sign((corners @ transform[2, :2] + transform[2, 2]).mean())
    seen = pixels_to_mm(grid[depth * side > 1e-6], transform)
    seen = np.vstack([seen[((seen >= lo) & (seen <= hi)).all(1)], keep])
    lo, hi = np.maximum(lo, seen.min(0)), np.minimum(hi, seen.max(0))

    # whole millimetres, easier to type in the design program
    wide, high = (int(v) for v in np.ceil(hi - lo))
    place = np.array([[PX_PER_MM, 0, -lo[0] * PX_PER_MM], [0, PX_PER_MM, -lo[1] * PX_PER_MM], [0, 0, 1.0]])
    flat = cv2.warpPerspective(
        blur_reference(image, corners),
        place @ transform,
        (wide * PX_PER_MM, high * PX_PER_MM),
        borderValue=(255, 255, 255),
    )
    return np.vstack([flat, _ruler(wide, high + STRIP_MM)])


def _ruler(wide_mm: int, high_mm: int) -> np.ndarray:
    strip = np.full((STRIP_MM * PX_PER_MM, wide_mm * PX_PER_MM, 3), 255, np.uint8)
    length = min(100, (wide_mm - 10) // 10 * 10)
    for mm in range(length + 1):
        tick = 50 if mm % 10 == 0 else 30 if mm % 5 == 0 else 18
        x = (5 + mm) * PX_PER_MM
        cv2.line(strip, (x, 0), (x, tick), (0, 0, 0), 2)
    text = f"{length} mm ruler.  Image: {wide_mm} x {high_mm} mm, 10 px = 1 mm"
    cv2.putText(strip, text, (50, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3)
    return strip


def save_true_size(path: Path, photo: np.ndarray) -> None:
    ok, data = cv2.imencode(".jpg", photo, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise OSError(f"could not save {path}")
    data = bytearray(data.tobytes())
    # write the real size in the file (dpi), opencv can't do that for jpg
    dpi = round(PX_PER_MM * 25.4)
    data[13:18] = struct.pack(">BHH", 1, dpi, dpi)
    Path(path).write_bytes(data)
