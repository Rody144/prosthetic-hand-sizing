import numpy as np

from hand_sizing.outline import palm_edges


def fake_hand_photo():
    # textured table + a skin-coloured palm 200 px wide (x 400..600)
    rng = np.random.default_rng(0)
    img = np.clip(rng.normal((70, 110, 140), 12, (1000, 1000, 3)), 0, 255).astype(np.uint8)
    img[400:850, 400:600] = (150, 175, 225)

    lm = np.zeros((21, 2), np.float32)
    lm[:] = (500, 600)
    lm[0] = (500, 830)                 # wrist
    lm[1] = (590, 750)                 # thumb base
    lm[5], lm[17] = (575, 430), (425, 430)   # index / pinky knuckles, 150 px apart
    lm[9], lm[13] = (525, 420), (475, 420)
    return img, lm


def test_palm_width_reaches_the_skin_edges():
    img, lm = fake_hand_photo()
    edges = palm_edges(img, lm)
    assert edges is not None
    width = np.linalg.norm(edges[0] - edges[1])
    assert 190 <= width <= 202  # true width 200 px, joint centres only 150


def test_no_contrast_gives_none():
    img = np.full((1000, 1000, 3), 128, np.uint8)
    _, lm = fake_hand_photo()
    assert palm_edges(img, lm) is None
