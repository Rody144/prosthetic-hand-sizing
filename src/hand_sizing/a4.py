# A reference rectangle of known size (A4 paper or a bank/ID card) is the ruler
# in the photo. After finding its 4 corners, a homography converts table points
# from px to mm (works even if the phone was a bit tilted).

import cv2
import numpy as np

from .rectangles import edge_needed, edge_support, find_rectangles, order_corners, shape_error, side_lengths, sides_on_table

A4_WIDTH_MM = 210.0
A4_HEIGHT_MM = 297.0

WORK_SIZE = 1000  # px, big enough to find the card, small enough to be quick
FIT_BEST = 15
MIN_SCORE = 0.8  # below this it is safer to say "not found"
# below this score, or with another shape almost as good, it was often not the card
# (15 wrong and 77 right photos of real cards)
SURE_SCORE, SURE_LEAD = 0.85, 0.06
HAND_LENGTH_MM = (85, 220)  # wrist to last finger point, small child to big adult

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


def _fit_sides(lab: np.ndarray, corners: np.ndarray, reach: float) -> np.ndarray | None:
    # Cards have rounded corners, so the rough corners sit a few px off and the
    # scale comes out wrong. Fit a line to each straight side instead, the real
    # corners are where the lines cross.
    t = np.linspace(0.12, 0.88, 80)  # skip the rounded ends

    lines = []
    for i in range(4):
        a, b = corners[i].astype(np.float64), corners[(i + 1) % 4].astype(np.float64)
        along = (b - a) / np.linalg.norm(b - a)
        out = np.array([-along[1], along[0]])

        def colour(shift: np.ndarray) -> np.ndarray:
            p = (a + np.outer(t, b - a)) + shift[..., None] * out
            x, y = p[..., 0].astype(np.float32), p[..., 1].astype(np.float32)
            return cv2.remap(lab, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

        # move both ends of the side in and out, keep the line with the
        # clearest colour change across it (table texture averages out)
        start, end = 0.0, 0.0
        for span, step in ((reach, reach / 12), (reach / 12, reach / 60)):
            moves = np.arange(-span, span + step / 2, step)
            s, e = (m.ravel() for m in np.meshgrid(start + moves, end + moves))
            shift = s[:, None] + (e - s)[:, None] * t
            strength = 0.0
            for gap in (0.5, 1.0, max(2.0, step / 2)):
                change = (colour(shift + gap) - colour(shift - gap)).mean(axis=1)
                strength = strength + np.linalg.norm(change, axis=1)
            k = strength.argmax()
            start, end = s[k], e[k]
        lines.append(np.cross([*(a + start * out), 1.0], [*(b + end * out), 1.0]))

    refined = []
    for i in range(4):
        x, y, w = np.cross(lines[i - 1], lines[i])
        if abs(w) < 1e-9:
            return None
        refined.append([x / w, y / w])
    return np.array(refined, dtype=np.float32)


def _smooth_lab(image: np.ndarray) -> np.ndarray:
    return cv2.GaussianBlur(cv2.cvtColor(image, cv2.COLOR_BGR2LAB), (3, 3), 0)


def _nearest_corner(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    # how far each corner of a is from the nearest one of b
    return np.linalg.norm(a[:, None] - b[None], axis=2).min(axis=1)


def _candidates(
    image: np.ndarray, size_mm: tuple[float, float], min_area_ratio: float, hand_px: np.ndarray | None
) -> list[tuple[float, np.ndarray]]:
    # (score, corners), best first
    # The rectangle with the clearest edges and the right shape (A4 = 1.41,
    # card = 1.59). When the hand is known it also has to be the right size next
    # to it, so the photo printed on an ID card can't pass for the whole card.
    f = min(1.0, WORK_SIZE / max(image.shape[:2]))
    small = cv2.resize(image, None, fx=f, fy=f, interpolation=cv2.INTER_AREA) if f < 1 else image
    lab = _smooth_lab(small)
    lab_float = lab.astype(np.float32)
    short, long = sorted(size_mm)
    ratio = long / short

    shortest, longest = np.sqrt(min_area_ratio * lab.shape[0] * lab.shape[1] * ratio), float(max(lab.shape))
    hand_outline = None
    if hand_px is not None:
        hand_length = np.linalg.norm(hand_px[12] - hand_px[0]) * f
        shortest, longest = (long * hand_length / mm for mm in reversed(HAND_LENGTH_MM))
        if long < 100:  # a hand may lie on a sheet of paper, but not on a card
            hand_outline = cv2.convexHull(hand_px.astype(np.float32) * f)

    needed = edge_needed(lab_float)

    def score(corners: np.ndarray) -> float:
        sides = edge_support(lab_float, corners, needed)
        off = shape_error(corners[None], ratio, lab.shape)[0]
        return float((sides.min() + sides.mean()) / 2 - 1.5 * max(0.0, off - 0.03))

    found = find_rectangles(lab, ratio, shortest, longest)
    if hand_outline is not None:
        found = [c for c in found if cv2.intersectConvexConvex(c, hand_outline)[0] < 0.05 * cv2.contourArea(c)]
    # fitting the sides is the slow part, so only for the most promising ones
    found = sorted(((score(c), c) for c in found), key=lambda f: -f[0])[:FIT_BEST]

    fitted_ones = []
    for before, corners in found:
        size = side_lengths(corners).mean()
        fitted = _fit_sides(lab_float, corners, 0.04 * size)
        if fitted is not None and score(fitted) >= before:
            before, corners = score(fitted), fitted
        fitted_ones.append((before, corners / f))
    return sorted(fitted_ones, key=lambda c: -c[0])


def detect_reference(
    image: np.ndarray,
    size_mm: tuple[float, float] = REFERENCES["a4"],
    min_area_ratio: float = 0.05,
    hand_px: np.ndarray | None = None,
) -> np.ndarray | None:
    return find_reference(image, size_mm, min_area_ratio, hand_px)[0]


def find_reference(
    image: np.ndarray, size_mm: tuple[float, float], min_area_ratio: float, hand_px: np.ndarray | None = None
) -> tuple[np.ndarray | None, bool]:
    # the corners, and whether it's clear that this is the card
    found = _candidates(image, size_mm, min_area_ratio, hand_px)
    if not found or found[0][0] < MIN_SCORE:
        return None, False

    # nearly as good: the outer one, a card can have a frame printed on it
    limit = max(MIN_SCORE, found[0][0] - 0.05)
    score, corners = max((c for c in found if c[0] >= limit), key=lambda c: cv2.contourArea(c[1]))
    size = side_lengths(corners).mean()
    others = [s for s, c in found if _nearest_corner(c, corners).max() > 0.08 * size]
    sure = score >= SURE_SCORE and score - max(others, default=0.0) >= SURE_LEAD

    # last bit on the full photo, only a small move so it can't slip onto the print
    full = _smooth_lab(image).astype(np.float32)
    for reach in (0.02, 0.015):
        fitted = _fit_sides(full, corners, reach * side_lengths(corners).mean())
        if fitted is None:
            break
        corners = fitted
    return corners.astype(np.float32), sure


def detect_a4(image: np.ndarray, min_area_ratio: float = 0.05) -> np.ndarray | None:
    return detect_reference(image, REFERENCES["a4"], min_area_ratio)


def image_to_mm_transform(
    corners: np.ndarray,
    size_mm: tuple[float, float] = REFERENCES["a4"],
    photo_shape: tuple[int, ...] | None = None,
) -> np.ndarray:
    # the longer side gets the longer real size, so any orientation works
    short, long = sorted(size_mm)
    tl, tr, br, bl = corners
    top = np.linalg.norm(tr - tl)
    left = np.linalg.norm(bl - tl)
    if photo_shape is not None:
        # from the side, the long side can look like the short one
        across, down = (np.linalg.norm(side) for side in sides_on_table(corners[None], photo_shape))
        if np.isfinite(across) and np.isfinite(down):
            top, left = across, down
    if top >= left:
        w, h = long, short
    else:
        w, h = short, long
    target = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    return cv2.getPerspectiveTransform(corners.astype(np.float32), target)


def pixels_to_mm(points_px: np.ndarray, transform: np.ndarray) -> np.ndarray:
    pts = np.asarray(points_px, dtype=np.float32).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(pts, transform).reshape(-1, 2)
