# how far the wrist bends, from a photo taken from the side

import numpy as np

# e-NABLE: the wrist should bend at least 30 degrees each way (enablingthefuture.org/which-design).
# In the Cyborg Beast study 20 to 30 degrees closed the fingers, and angles from photos were
# about 10 degrees away from a goniometer (doi.org/10.1186/s13104-015-0971-9).
NEEDED = 30
PHOTO_OFF = 10
# a wrist hardly ever goes further than this, so one of the points is probably wrong
MOST = 100
SHORTEST = 0.05  # of the photo's longest side, closer points don't give a direction


def bend_angle(forearm, wrist, palm) -> float:
    # 0 = the hand is straight with the forearm
    a = np.subtract(wrist, forearm).astype(float)
    b = np.subtract(palm, wrist).astype(float)
    return float(np.degrees(np.arctan2(abs(a[0] * b[1] - a[1] * b[0]), a @ b)))


def in_order(points) -> list:
    # The wrist is between the other two, so it's the point across from the longest side.
    # Then it doesn't matter which one was clicked first (quick clicks can arrive in another order).
    a, b, c = (np.asarray(p, dtype=float) for p in points)
    sides = [np.linalg.norm(b - c), np.linalg.norm(a - c), np.linalg.norm(a - b)]
    rest = list(points)
    wrist = rest.pop(int(np.argmax(sides)))
    return [rest[0], wrist, rest[1]]


def points_usable(points, photo_shape) -> bool:
    forearm, wrist, palm = np.asarray(points, dtype=float)
    shortest = SHORTEST * max(photo_shape[:2])
    far = min(np.linalg.norm(wrist - forearm), np.linalg.norm(palm - wrist)) >= shortest
    return bool(far and bend_angle(forearm, wrist, palm) <= MOST)


def wrist_enough(down: float, up: float) -> str:
    # down: towards the palm, up: towards the back of the hand
    worst = min(down, up)
    if worst >= NEEDED + PHOTO_OFF:
        return "yes"
    return "unsure" if worst >= NEEDED - PHOTO_OFF else "no"
