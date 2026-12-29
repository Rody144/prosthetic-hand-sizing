# how a child's palm grows, to know when the printed hand will be too small

import numpy as np

# Middle palm width (mm) at each birthday, from 2,500 children (Snyder 1977). Boys and girls
# are less than 3 mm apart until 12, after that they grow very differently.
AGES = range(3, 13)
PALM_MM = (51.5, 54.1, 56.4, 59.1, 61.8, 64.0, 66.1, 68.6, 71.2, 73.5)
# e-NABLE doesn't give hands to children under 3, small parts are a choking risk
TOO_YOUNG = 3
GROWN = 16


def usual_palm(age: float) -> float:
    return float(np.interp(age, AGES, PALM_MM))


def palm_later(palm_mm: float, age: float, years: float) -> float | None:
    # A child with a wide palm keeps a wide palm. None outside the ages in the table
    if age < AGES[0] or age + years > AGES[-1]:
        return None
    return palm_mm * usual_palm(age + years) / usual_palm(age)
