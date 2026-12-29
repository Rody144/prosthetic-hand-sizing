import pytest

from hand_sizing.growth import palm_later, usual_palm


def test_a_palm_grows_a_few_mm_every_year():
    for age in range(3, 12):
        for size in (0.9, 1, 1.1):
            palm = size * usual_palm(age)
            assert 1.5 < palm_later(palm, age, 1) - palm < 4
    assert palm_later(60, 7.5, 0) == pytest.approx(60)


def test_no_guess_outside_the_table():
    assert palm_later(50, 2.5, 1) is None
    assert palm_later(70, 11.5, 1) is None
