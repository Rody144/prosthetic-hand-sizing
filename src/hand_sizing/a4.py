# A reference rectangle of known size (A4 paper or a bank/ID card) is the ruler
# in the photo. After finding its 4 corners, a homography converts table points
# from px to mm (works even if the phone was a bit tilted).

import cv2
import numpy as np

A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0

# short side, long side in mm
REFERENCES = {
    "a4": (A4_WIDTH_MM, A4_HEIGHT_MM),
    "card": (53.98, 85.6),  # ISO ID-1: bank cards, national ID, most plastic cards
}


def parse_reference(text: str) -> tuple[float, float]:
    # "a4", "card", or a custom size like "148x210"
    key = text.strip().lower()
    if key in REFERENCES:
        return REFERENCES[key]
    try:
        a, b = (float(v) for v in key.split("x"))
    except ValueError:
        raise ValueError(f"unknown reference '{text}', use a4, card or WxH in mm") from None
    if a <= 0 or b <= 0:
        raise ValueError("reference size must be positive")
    return min(a, b), max(a, b)


def order_corners(pts: np.ndarray) -> np.ndarray:
    # TL, TR, BR, BL
    pts = pts.reshape(4, 2).astype(np.float32)
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()
    return np.array(
        [pts[np.argmin(s)], pts[np.argmin(d)], pts[np.argmax(s)], pts[np.argmax(d)]],
        dtype=np.float32,
    )


def _candidate_masks(image: np.ndarray) -> list[np.ndarray]:
    # the reference can be brighter than the table (white paper), darker,
    # or just more colourful (a printed card), so try all three
    gray = cv2.GaussianBlur(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    sat = cv2.GaussianBlur(cv2.cvtColor(image, cv2.COLOR_BGR2HSV)[:, :, 1], (5, 5), 0)
    _, bright = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, dark = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    _, colour = cv2.threshold(sat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = np.ones((7, 7), np.uint8)
    return [
        cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel), cv2.MORPH_CLOSE, kernel)
        for m in (bright, colour, dark)
    ]


def _four_corners(contour: np.ndarray) -> np.ndarray | None:
    # printed text or a worn edge can dent the outline, so simplify the
    # convex hull a bit more each time until it becomes a quadrilateral
    hull = cv2.convexHull(contour)
    perimeter = cv2.arcLength(hull, True)
    for eps in (0.02, 0.03, 0.04, 0.05):
        approx = cv2.approxPolyDP(hull, eps * perimeter, True)
        if len(approx) == 4:
            # the shape should actually fill its quadrilateral (a hand won't)
            if cv2.contourArea(contour) / max(cv2.contourArea(approx), 1e-6) > 0.85:
                return approx
            return None
    return None


def detect_reference(
    image: np.ndarray,
    size_mm: tuple[float, float] = REFERENCES["a4"],
    min_area_ratio: float = 0.05,
    ratio_tolerance: float = 0.25,
) -> np.ndarray | None:
    # biggest 4-sided shape, not touching the photo edges, with roughly the
    # right long/short ratio (A4 = 1.41, card = 1.59)
    h, w = image.shape[:2]
    margin = 3
    min_area = min_area_ratio * h * w
    short, long = sorted(size_mm)
    expected_ratio = long / short

    best, best_area = None, 0.0
    for mask in _candidate_masks(image):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < min_area or area <= best_area or area > 0.9 * h * w:
                continue
            approx = _four_corners(contour)
            if approx is None:
                continue
            xs, ys = approx[:, 0, 0], approx[:, 0, 1]
            if xs.min() < margin or ys.min() < margin or xs.max() > w - 1 - margin or ys.max() > h - 1 - margin:
                continue
            c = order_corners(approx)
            sides = [np.linalg.norm(c[i] - c[(i + 1) % 4]) for i in range(4)]
            a, b = (sides[0] + sides[2]) / 2, (sides[1] + sides[3]) / 2
            ratio = max(a, b) / max(min(a, b), 1e-6)
            if abs(ratio - expected_ratio) / expected_ratio > ratio_tolerance:
                continue
            best, best_area = c, area
    return best


def detect_a4(image: np.ndarray, min_area_ratio: float = 0.05) -> np.ndarray | None:
    return detect_reference(image, REFERENCES["a4"], min_area_ratio)


def image_to_mm_transform(
    corners: np.ndarray, size_mm: tuple[float, float] = REFERENCES["a4"]
) -> np.ndarray:
    # the longer side in the photo gets the longer real size, so any orientation works
    short, long = sorted(size_mm)
    tl, tr, br, bl = corners
    top = np.linalg.norm(tr - tl)
    left = np.linalg.norm(bl - tl)
    if top >= left:
        w, h = long, short
    else:
        w, h = short, long
    target = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    return cv2.getPerspectiveTransform(corners.astype(np.float32), target)


def pixels_to_mm(points_px: np.ndarray, transform: np.ndarray) -> np.ndarray:
    pts = np.asarray(points_px, dtype=np.float32).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(pts, transform).reshape(-1, 2)
