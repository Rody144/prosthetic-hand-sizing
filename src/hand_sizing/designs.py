# known prosthetic designs and the hand they fit at 100%

import math
from dataclasses import dataclass

from .measure import scaling_percent


@dataclass(frozen=True)
class Design:
    name: str
    hand_width_mm: float
    hand_length_mm: float
    url: str
    credit: str


# size from e-NABLE's own sizing sheet:
# https://docs.google.com/spreadsheets/d/1IjFFsixev8calLYXdrMhQTfqHhbnV1HBrCFz7GV39ok
PHOENIX = Design(
    name="UnLimbited Phoenix",
    hand_width_mm=65,
    hand_length_mm=135,
    url="https://www.thingiverse.com/thing:1674320",
    credit="Team UnLimbited, CC BY-NC 4.0",
)

STEP = 5  # the sizing sheet goes in steps of 5%
FAR_APART = 15


@dataclass
class DesignScale:
    percent: int  # what to print at
    by_width: float
    by_length: float

    @property
    def far_apart(self) -> bool:
        # width and length ask for quite different sizes, someone should look at it
        return abs(self.by_width - self.by_length) > FAR_APART


def scale_for(design: Design, palm_width_mm: float, hand_length_mm: float) -> DesignScale:
    # e-NABLE: a device that is too narrow is the real problem, extra length isn't.
    # So the width decides, rounded up.
    by_width = scaling_percent(palm_width_mm, design.hand_width_mm)
    by_length = scaling_percent(hand_length_mm, design.hand_length_mm)
    percent = STEP * math.ceil(round(by_width, 1) / STEP)
    return DesignScale(percent=percent, by_width=by_width, by_length=by_length)
