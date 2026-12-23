# known prosthetic designs and the hand they fit at 100%

import math
from dataclasses import dataclass

from .measure import scaling_percent


@dataclass(frozen=True)
class Design:
    name: str
    hand_width_mm: float
    hand_length_mm: float
    inside_mm: float  # narrowest space for the palm
    url: str
    credit: str


# Both Phoenix hands are on e-NABLE's list of recommended designs. The size is the
# "Phoenix" one in e-NABLE's sizing sheet:
# https://docs.google.com/spreadsheets/d/1hTFhkZDKcz4XKO2ZNeZNMyDohE3qjVQdz4fSu-yYQyk
# That's the width of the printed palm from outside. I measured the v3 file: about 65 mm
# outside, 51 to 55 mm inside. v3 is built from the UnLimbited one, so both use the same.
PHOENIX = Design(
    name="UnLimbited Phoenix",
    hand_width_mm=65,
    hand_length_mm=135,
    inside_mm=51,
    url="https://www.thingiverse.com/thing:1674320",
    credit="Team UnLimbited, CC BY-NC 4.0",
)
PHOENIX_V3 = Design(
    name="e-NABLE Phoenix v3",
    hand_width_mm=65,
    hand_length_mm=135,
    inside_mm=51,
    url="https://www.thingiverse.com/thing:4056253",
    credit="e-NABLE, CC BY",
)
DESIGNS = {"phoenix": PHOENIX, "phoenix-v3": PHOENIX_V3}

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
