# an arm that ends above the elbow: tape measurements for the prosthetist, and if there is room for an elbow
# Lengths and the 14 cm are from https://www.mdpi.com/2306-5354/12/7/765

ELBOW_UNIT = 140  # mm, the average prosthetic elbow
TAPE = 10  # mm, a tape on a shoulder is not better than this
SHORT = 0.30  # surgeons try to keep at least 25-30% of the upper arm
UPPER_ARM = 0.206  # of the height, shoulder to elbow, 6,068 adults in ANSUR II
UPPER_ARM_OFF = 20  # mm, 95% of them are closer than this
ADULT = 1400  # mm, the shortest height in those tables
# mm, wide enough for a child of 3 and a big adult
LIMITS = {"limb": (30, 480), "upper": (150, 480), "fore": (120, 560), "armpit": (100, 700), "middle": (100, 700)}
# elbow to thumb tip next to shoulder to elbow. Outside this one of them is wrong
FORE_TO_UPPER = (0.8, 1.45)


def tape_mm(text, key):
    # 31.5 or "31.5 cm", some write 315 mm. None if it can't be this part of the arm
    text = (text or "").lower().replace("cm", "").replace("mm", "").replace("سم", "").replace("مم", "")
    try:
        value = float(text.strip().replace(",", ".").replace("٫", "."))
    except ValueError:
        return None
    value = value * 10 if value < 80 else value
    low, high = LIMITS[key]
    return value if low <= value <= high else None


def upper_from_height(height):
    return height * UPPER_ARM if height and height >= ADULT else None


def elbow_room(limb, upper, guessed=False):
    # what is left under the limb for an elbow: (mm, "yes" / "close" / "no"), or None when the limb is longer than the arm
    off = UPPER_ARM_OFF if guessed else TAPE
    room = upper - limb
    if room < -off:
        return None
    return max(room, 0), "yes" if room >= ELBOW_UNIT + off else "close" if room > ELBOW_UNIT - off else "no"
