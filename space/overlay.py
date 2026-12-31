# the printed palm drawn over the real-size photo, to see if the hand fits inside

import json
from pathlib import Path

import cv2
import numpy as np
from hand_sizing.designs import DESIGNS

SHAPE = json.loads(Path(__file__).with_name("phoenix_palm.json").read_text(encoding="utf-8"))
# the palm is open at the wrist, so the walls go on there
WALLS = np.array([[SHAPE["inside"][0][0], -300], *SHAPE["inside"], [SHAPE["inside"][-1][0], -300]], np.float32)
NARROWEST = DESIGNS["phoenix-v3"].inside_mm
PADDING_MM = 2  # the least room to keep for the padding. My own choice
MOST_TURN = 5  # degrees. Two clicks that are 2 mm off turn a 50 mm wrist that much
EDGE_MM = 4  # how far a click can move to reach the edge of the hand
OUTSIDE, INSIDE = (0, 120, 255), (255, 90, 0)  # orange and blue, in BGR


def to_edge(photo: np.ndarray, point: list, px_per_mm: float) -> list:
    # a finger on a phone misses by a few mm, so move the click to the strongest edge near it.
    # Colour counts more than light, or a shadow could win. No clear edge: the click stays where it is
    high, wide = photo.shape[:2]
    x, y = np.asarray(point, float) * px_per_mm
    far = int((EDGE_MM + 2) * px_per_mm)
    left, top = max(int(x) - far, 0), max(int(y) - far, 0)
    near = photo[top : min(int(y) + far, high), left : min(int(x) + far, wide)]
    if min(near.shape[:2]) < 3:
        return list(point)
    lab = cv2.cvtColor(near.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
    lab = cv2.GaussianBlur(lab, (0, 0), 0.5 * px_per_mm)
    across, down = (cv2.Sobel(lab, cv2.CV_32F, *way, ksize=3) / 8 for way in ((1, 0), (0, 1)))
    edge = np.sqrt((across**2 + down**2) @ np.array([0.25, 1, 1], np.float32))
    ys, xs = np.mgrid[top : top + near.shape[0], left : left + near.shape[1]]
    away = np.hypot(xs - x, ys - y) / px_per_mm
    # between two edges, the closer one is more likely
    row, column = np.unravel_index(np.argmax(edge * np.exp(-(away**2) / 18) * (away <= EDGE_MM)), edge.shape)
    if edge[row, column] < 2.5 * np.median(edge) + 0.15:
        return list(point)
    return [float(left + column) / px_per_mm, float(top + row) / px_per_mm]


def limb_size(points: list) -> tuple[float, float]:
    # points: the thumb side of the wrist, its other side, the end of the palm (the widest sides can come after).
    # The width of the wrist and how far the palm goes past it, like the points, in mm
    thumb, other, end = np.asarray(points[:3], float)
    across = (thumb - other) / np.linalg.norm(thumb - other)
    x, y = end - (thumb + other) / 2
    return float(np.linalg.norm(thumb - other)), float(abs(x * across[1] - y * across[0]))


def axes(points: list) -> tuple[np.ndarray, np.ndarray]:
    # the middle of the wrist, and which way the thumb and the fingers go. The clicks say it,
    # so it works for both hands, and for a photo from any side
    thumb, other, end = np.asarray(points[:3], float)
    across = (thumb - other) / np.linalg.norm(thumb - other)
    up = np.array([across[1], -across[0]])
    middle = (thumb + other) / 2
    return middle, np.array([across, up if up @ (end - middle) > 0 else -up])


def turned(degrees: float) -> np.ndarray:
    a = np.radians(degrees)
    return np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


def settle(points: list, percent: float) -> tuple[float, float, float]:
    # an arm can turn and move a little inside the palm, and two clicks don't give the direction of the wrist
    # exactly. So try a few places and keep the one with the most room: (room in mm, degrees, mm to the thumb side).
    # Room is how far the tightest point after the wrist is from the wall. Below 0 it doesn't go in
    middle, way = axes(points)
    limb = (np.asarray(points[2:], float) - middle) @ way.T
    slack = max(0.0, (NARROWEST * percent / 100 - limb_size(points)[0]) / 2 - PADDING_MM)
    best = (-np.inf, 0.0, 0.0)
    # nearest to the clicks first, so it only moves when that helps
    for degrees in sorted(range(-MOST_TURN, MOST_TURN + 1), key=abs):
        for move in (0, -slack / 2, slack / 2, -slack, slack):
            places = (limb @ turned(degrees) + (move, 0)) * 100 / percent
            space = min(cv2.pointPolygonTest(WALLS, (float(x), float(y)), True) for x, y in places) * percent / 100
            if space > best[0] + 0.05:
                best = (space, degrees, move)
    return best


def room(points: list, percent: float) -> float:
    return settle(points, percent)[0]


def place_palm(points: list, percent: float) -> dict:
    # the hinge goes in the middle of the wrist, then the palm settles around the hand when all its points are there
    middle, way = axes(points)
    _, degrees, move = settle(points, percent) if len(points) > 3 else (0, 0, 0)
    return {k: middle + (percent / 100 * np.array(SHAPE[k]) - (move, 0)) @ turned(-degrees) @ way for k in ("outside", "inside")}


def inside_length(percent: float) -> float:
    return max(y for _, y in SHAPE["inside"]) * percent / 100


def smallest_size(points: list, sizes: range) -> int | None:
    # the first size where the wrist and all the points have room for the padding
    wrist, _ = limb_size(points)
    for percent in sizes:
        if NARROWEST * percent / 100 - wrist >= 2 * PADDING_MM and room(points, percent) >= PADDING_MM:
            return percent
    return None


def draw_palm(photo: np.ndarray, points: list, percent: float, px_per_mm: float) -> np.ndarray:
    out = photo.copy()
    thick = max(2, round(0.7 * px_per_mm))
    if len(points) >= 3:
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
    if len(points) >= 3:
        # on the picture too, for whoever gets it later
        text, size = f"Printed palm at {percent:g}%", 0.3 * px_per_mm
        (_, high), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, size, thick)
        for colour, width in (((0, 0, 0), 3 * thick), ((255, 255, 255), thick)):
            cv2.putText(out, text, (2 * high, 3 * high), cv2.FONT_HERSHEY_SIMPLEX, size, colour, width, cv2.LINE_AA)
    return out
