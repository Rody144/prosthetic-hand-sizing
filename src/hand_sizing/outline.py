# Palm width to the skin edges (what a tape/ruler measures), not between
# joint centres. A colour model is learned from the middle of the palm and
# from the table around the hand, then I walk out along the knuckle line
# until the pixels stop looking like skin.

import cv2
import numpy as np

PALM = [0, 1, 5, 9, 13, 17]
WRIST, INDEX_MCP, PINKY_MCP = 0, 5, 17


def _gaussian(lab: np.ndarray, sel: np.ndarray):
    x = lab[sel]
    mu = x.mean(axis=0)
    cov = np.cov(x.T) + np.eye(3)  # +I keeps it invertible on flat colours
    return mu, np.linalg.inv(cov), np.log(np.linalg.det(cov))


def _neg_log_likelihood(lab: np.ndarray, g) -> np.ndarray:
    mu, inv_cov, log_det = g
    d = lab - mu
    return np.einsum("ijk,kl,ijl->ij", d, inv_cov, d) + log_det


def skin_mask(image: np.ndarray, landmarks_px: np.ndarray) -> np.ndarray | None:
    h, w = image.shape[:2]
    lm = np.asarray(landmarks_px, dtype=np.float32)
    span = float(np.linalg.norm(lm[WRIST] - lm[9]))
    if span < 10:
        return None
    k3 = np.ones((3, 3), np.uint8)

    palm = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(palm, cv2.convexHull(lm[PALM].astype(np.int32)), 255)
    palm = cv2.erode(palm, k3, iterations=max(1, int(span * 0.08)))

    hull = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(hull, cv2.convexHull(lm.astype(np.int32)), 255)
    inner = cv2.dilate(hull, k3, iterations=max(1, int(span * 0.25)))
    outer = cv2.dilate(hull, k3, iterations=max(2, int(span * 0.6)))
    table = (outer > 0) & (inner == 0)

    if palm.sum() == 0 or table.sum() == 0:
        return None

    # median blur hides the table's texture, Lab separates skin tone better than BGR
    lab = cv2.cvtColor(cv2.medianBlur(image, 9), cv2.COLOR_BGR2LAB).astype(np.float64)
    skin = _neg_log_likelihood(lab, _gaussian(lab, palm > 0)) < _neg_log_likelihood(
        lab, _gaussian(lab, table)
    )
    return cv2.morphologyEx(skin.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))


def _walk_to_edge(mask: np.ndarray, start: np.ndarray, direction: np.ndarray, max_len: float):
    d = direction / np.linalg.norm(direction)
    last = start
    for t in range(int(max_len)):
        p = start + d * t
        x, y = int(round(p[0])), int(round(p[1]))
        if not (0 <= x < mask.shape[1] and 0 <= y < mask.shape[0]) or mask[y, x] == 0:
            return last
        last = p
    return last


def palm_edges(image: np.ndarray, landmarks_px: np.ndarray) -> tuple[np.ndarray, np.ndarray] | None:
    """Two skin-edge points across the knuckles (pixels), or None if it fails."""
    mask = skin_mask(image, landmarks_px)
    if mask is None:
        return None
    lm = np.asarray(landmarks_px, dtype=np.float64)
    a, b = lm[INDEX_MCP], lm[PINKY_MCP]
    span = np.linalg.norm(a - b)
    down = lm[WRIST] - (a + b) / 2

    # the palm is widest just below the knuckles; try a few lines there and
    # keep the median one so a single noisy line can't skew the result
    candidates = []
    for k in np.linspace(0, 0.25, 6):
        pa = _walk_to_edge(mask, a + down * k, a - b, span)
        pb = _walk_to_edge(mask, b + down * k, b - a, span)
        candidates.append((np.linalg.norm(pa - pb), pa, pb))
    candidates.sort(key=lambda c: c[0])
    width, pa, pb = candidates[len(candidates) // 2]

    if width <= span * 1.02:  # never left the joint centres -> mask didn't work
        return None
    return pa, pb
