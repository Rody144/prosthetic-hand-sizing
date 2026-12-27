# Find rectangles of a known shape from the straight edges in a photo.
#
# Looking for one clean blob doesn't work for real cards: a photo, a stripe or
# text splits the card into pieces. The four straight sides are always there.

import cv2
import numpy as np

SHAPE_TOLERANCE = 0.17  # how far long/short may be off (the phone is never exactly level)
# colour change (LAB) that counts as an edge: a white card on a white table only
# gives a faint one, on a busy background it has to be clear
FAINT_EDGE, CLEAR_EDGE = 6, 12
BOOST = 3  # contrast added before looking for lines
LINES_PER_DIRECTION = 70
FOCAL = 0.75  # focal length / long side of the photo, about the same for the main camera of most phones
TILT_COST = 0.2  # between two that fit, prefer the one that needs less tilt
PER_DIRECTION = 300
KEEP = 100


def order_corners(pts: np.ndarray) -> np.ndarray:
    # TL, TR, BR, BL
    pts = pts.reshape(4, 2).astype(np.float32)
    # go around the centre, so a card turned 45 degrees can't use a corner twice
    x, y = (pts - pts.mean(axis=0)).T
    pts = pts[np.argsort(np.arctan2(y, x))]
    return np.roll(pts, -int(np.argmin(pts.sum(axis=1))), axis=0)


def side_lengths(corners: np.ndarray) -> np.ndarray:
    return np.linalg.norm(corners - np.roll(corners, -1, axis=0), axis=1)


def long_to_short(corners: np.ndarray) -> float:
    s = side_lengths(corners)
    a, b = s[0] + s[2], s[1] + s[3]
    return float(max(a, b) / max(min(a, b), 1e-6))


def sides_on_table(quads: np.ndarray, photo_shape: tuple[int, ...]) -> tuple[np.ndarray, np.ndarray]:
    # The top and left side of each quad (n x 4 x 2) as they really lie in front of the
    # camera, in 3D (Zhang & He, whiteboard scanning, 2003). The size is unknown, only
    # their directions and how long they are next to each other mean something.
    height, width = photo_shape[:2]
    m = np.ones((len(quads), 4, 3))
    m[..., :2] = (quads.astype(np.float64) - [width / 2, height / 2]) / (FOCAL * max(height, width))
    tl, tr, br, bl = m.transpose(1, 0, 2)
    dot = lambda a, b: (a * b).sum(axis=1, keepdims=True)
    with np.errstate(all="ignore"):
        k2 = dot(np.cross(tl, br), bl) / dot(np.cross(tr, br), bl)
        k3 = dot(np.cross(tl, br), tr) / dot(np.cross(bl, br), tr)
        return k2 * tr - tl, k3 * bl - tl


def shape_error(quads: np.ndarray, ratio: float, photo_shape: tuple[int, ...]) -> np.ndarray:
    # How far each quad (n x 4 x 2) is from a rectangle with this long/short ratio, 0 = exact.
    # From a tilted phone a card looks squashed and its sides aren't parallel, so also work
    # out the shape it would have on the table.
    q = quads.astype(np.float64)
    sides = np.linalg.norm(q - np.roll(q, -1, axis=1), axis=2)
    seen = (sides[:, 0] + sides[:, 2]) / np.maximum(sides[:, 1] + sides[:, 3], 1e-6)
    flat = np.abs(np.abs(np.log(np.maximum(seen, 1e-6))) - np.log(ratio))
    # opposite sides of different length, or corners that aren't square, also mean a tilt
    uneven = np.abs(np.log(np.maximum(sides[:, :2], 1e-6) / np.maximum(sides[:, 2:], 1e-6))).sum(axis=1)
    e = np.roll(q, -1, axis=1) - q
    across, down = e[:, 0] - e[:, 2], e[:, 1] - e[:, 3]
    size = np.linalg.norm(across, axis=1) * np.linalg.norm(down, axis=1)
    flat = flat + uneven / 2 + np.abs((across * down).sum(axis=1)) / np.maximum(size, 1e-6) / 2

    across, down = sides_on_table(q, photo_shape)
    with np.errstate(all="ignore"):
        a, d = np.linalg.norm(across, axis=1), np.linalg.norm(down, axis=1)
        real = np.abs(np.abs(np.log(a / d)) - np.log(ratio)) + np.abs((across * down).sum(axis=1) / (a * d)) / 2
    return np.minimum(flat, np.where(np.isfinite(real), real, np.inf) + TILT_COST * flat)


def _straight_edges(lab: np.ndarray, min_length: float) -> np.ndarray:
    # n x 4 (x1, y1, x2, y2), from brightness and both colour channels
    # at half size the table texture fades and a side stays in one piece
    half = cv2.resize(lab, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    # more contrast, or the edge of a white card on a white table is missed
    half = half.astype(np.float32)
    half = np.clip((half - cv2.GaussianBlur(half, (0, 0), 15)) * BOOST + 128, 0, 255).astype(np.uint8)
    detector = cv2.createLineSegmentDetector()
    found = [detector.detect(channel)[0] for channel in cv2.split(half)]
    found = [f[:, 0] for f in found if f is not None]
    if not found:
        return np.zeros((0, 4))
    edges = (np.concatenate(found).astype(np.float64) + 0.5) * 2 - 0.5
    return edges[np.hypot(edges[:, 2] - edges[:, 0], edges[:, 3] - edges[:, 1]) > min_length]


def _edge_map(lab: np.ndarray) -> np.ndarray:
    # 0..1, how clear the edge is at each pixel
    strength = np.zeros(lab.shape[:2], np.float32)
    for channel in cv2.split(lab):
        dx, dy = cv2.Scharr(channel, cv2.CV_32F, 1, 0), cv2.Scharr(channel, cv2.CV_32F, 0, 1)
        strength = np.maximum(strength, np.abs(dx) + np.abs(dy))
    return cv2.dilate(np.minimum(strength / (32 * FAINT_EDGE), 1), np.ones((3, 3), np.uint8))


def find_rectangles(lab: np.ndarray, ratio: float, shortest: float, longest: float) -> list[np.ndarray]:
    # rectangles whose long side is between shortest and longest (px), clearest first
    height, width = lab.shape[:2]
    edges = _straight_edges(lab, 0.12 * shortest)
    if len(edges) < 4:
        return []
    clear = _edge_map(lab)

    start, end = edges[:, :2], edges[:, 2:]
    middle = (start + end) / 2
    length = np.linalg.norm(end - start, axis=1)
    angle = np.degrees(np.arctan2(*(end - start).T[::-1])) % 180
    ones = np.ones((len(edges), 1))
    line = np.cross(np.hstack([start, ones]), np.hstack([end, ones]))

    def pairs(direction: float, across: np.ndarray):
        # two parallel edges, the right distance apart
        off = np.abs((angle - direction + 90) % 180 - 90)
        near = np.flatnonzero(off <= 18)
        near = near[np.argsort(-length[near])][:LINES_PER_DIRECTION]
        i, j = np.triu_indices(len(near), 1)
        i, j = near[i], near[j]
        gap = np.abs((middle[i] - middle[j]) @ across)
        ok = (gap > 0.6 * shortest / ratio) & (gap < 1.05 * longest)
        return i[ok], j[ok], gap[ok]

    corners, scores = [], []
    for direction in range(0, 90, 10):
        c, s = np.cos(np.radians(direction)), np.sin(np.radians(direction))
        u, v = np.array([c, s]), np.array([-s, c])
        a1, a2, height_px = pairs(direction, v)
        b1, b2, width_px = pairs(direction + 90, u)
        if not len(a1) or not len(b1):
            continue

        big = np.maximum(height_px[:, None], width_px)
        shape = big / np.minimum(height_px[:, None], width_px)
        x, y = np.nonzero((shape > 0.7 * ratio) & (shape < 1.5 * ratio) & (big > shortest) & (big < longest))
        a1, a2, height_px, b1, b2, width_px = a1[x], a2[x], height_px[x], b1[y], b2[y], width_px[y]

        # each edge has to lie along the rectangle, not further down the same line
        cu, cv_ = (middle[b1] + middle[b2]) @ u / 2, (middle[a1] + middle[a2]) @ v / 2
        ok = np.ones(len(a1), bool)
        for edge in (a1, a2):
            ok &= np.abs(middle[edge] @ u - cu) < 0.55 * width_px
        for edge in (b1, b2):
            ok &= np.abs(middle[edge] @ v - cv_) < 0.55 * height_px
        a1, a2, b1, b2 = a1[ok], a2[ok], b1[ok], b2[ok]
        if not len(a1):
            continue

        q = np.stack([np.cross(line[p], line[r]) for p, r in ((a1, b1), (a1, b2), (a2, b2), (a2, b1))], axis=1)
        q = q[..., :2] / q[..., 2:]
        inside = (q.min(axis=(1, 2)) > 2) & (q[..., 0].max(axis=1) < width - 3) & (q[..., 1].max(axis=1) < height - 3)
        q = q[inside]
        q = q[shape_error(q, ratio, lab.shape) < SHAPE_TOLERANCE]
        if not len(q):
            continue

        # how much of each side is really an edge in the photo
        t = np.linspace(0.08, 0.92, 24)[:, None]
        p = (q[:, :, None] * (1 - t) + np.roll(q, -1, axis=1)[:, :, None] * t).round().astype(int)
        sides = clear[p[..., 1], p[..., 0]].mean(axis=2)
        score = (sides.min(axis=1) + sides.mean(axis=1)) / 2
        best = np.argsort(-score)[:PER_DIRECTION]
        best = best[score[best] > 0.5]
        corners.append(q[best])
        scores.append(score[best])

    if not corners:
        return []
    corners, scores = np.concatenate(corners), np.concatenate(scores)
    kept: list[np.ndarray] = []
    for k in np.argsort(-scores):
        q = order_corners(corners[k])
        if all(np.abs(q - other).max() > 0.06 * shortest for other in kept):
            kept.append(q)
        if len(kept) == KEEP:
            break
    return kept


def edge_needed(lab: np.ndarray) -> float:
    # how much the colour changes in most of the photo, so how much an edge has to stand out
    across = np.linalg.norm(lab[:, 4:] - lab[:, :-4], axis=2)
    down = np.linalg.norm(lab[4:] - lab[:-4], axis=2)
    usual = np.percentile(np.maximum(across[4:], down[:, 4:]), 75)
    return float(np.clip(usual, FAINT_EDGE, CLEAR_EDGE))


def side_consistency(lab: np.ndarray, corners: np.ndarray) -> float:
    # A card is one thing on top of another, so the colour changes the same way all along
    # a side. Along lines of text, bricks or checked cloth it goes back and forth.
    # 1 = always the same way, 0 = no direction at all. For the worst side
    t = np.linspace(0.1, 0.9, 60)[:, None]
    worst = 1.0
    for a, b in zip(corners.astype(np.float64), np.roll(corners, -1, axis=0).astype(np.float64)):
        out = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
        inner, outer = (
            cv2.remap(lab, *((a + t * (b - a) + d * out).astype(np.float32).T[..., None]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            for d in (-5, 5)
        )
        change = (outer - inner)[:, 0]
        usual = np.linalg.norm(change, axis=1).mean()
        worst = min(worst, float(np.linalg.norm(change.mean(axis=0)) / max(usual, 1e-6)))
    return worst


def edge_support(lab: np.ndarray, corners: np.ndarray, needed: float) -> np.ndarray:
    # for each side, 0..1: how much of it has a colour change right across it
    t = np.linspace(0.1, 0.9, 60)[:, None]
    support = []
    for a, b in zip(corners.astype(np.float64), np.roll(corners, -1, axis=0).astype(np.float64)):
        out = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
        inner, outer = (
            cv2.remap(lab, *((a + t * (b - a) + d * out).astype(np.float32).T[..., None]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            for d in (-2, 2)
        )
        change = np.linalg.norm(outer - inner, axis=-1)
        support.append(np.minimum(change / needed, 1).mean())
    return np.array(support)
