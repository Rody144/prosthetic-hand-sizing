import os
import sys
import warnings
from contextlib import contextmanager
from dataclasses import dataclass

import cv2
import mediapipe as mp
import numpy as np

# protobuf deprecation noise from inside mediapipe
warnings.filterwarnings("ignore", category=UserWarning, module="google.protobuf")


@contextmanager
def _quiet_stderr():
    # MediaPipe's C++ side prints INFO/W0000 lines straight to stderr,
    # env vars don't stop them, so mute stderr while it runs
    sys.stderr.flush()
    saved = os.dup(2)
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, 2)
    try:
        yield
    finally:
        os.dup2(saved, 2)
        os.close(devnull)
        os.close(saved)


@dataclass
class HandDetection:
    landmarks_px: np.ndarray  # (21, 2) pixel coordinates
    handedness: str  # "Left" or "Right" (real side, not mirrored)
    score: float


def detect_hand(image: np.ndarray, min_confidence: float = 0.5) -> HandDetection | None:
    # MediaPipe Hands -> 21 points (returns None if no hand)
    h, w = image.shape[:2]
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    with _quiet_stderr(), mp.solutions.hands.Hands(
        static_image_mode=True, max_num_hands=1, min_detection_confidence=min_confidence
    ) as hands:
        result = hands.process(rgb)

    if not result.multi_hand_landmarks:
        return None

    landmarks = result.multi_hand_landmarks[0].landmark
    points = np.array([[lm.x * w, lm.y * h] for lm in landmarks], dtype=np.float32)
    label = result.multi_handedness[0].classification[0]
    # MediaPipe assumes a mirrored selfie image, so for a normal photo the label is swapped
    side = {"Left": "Right", "Right": "Left"}.get(label.label, label.label)
    return HandDetection(landmarks_px=points, handedness=side, score=label.score)
