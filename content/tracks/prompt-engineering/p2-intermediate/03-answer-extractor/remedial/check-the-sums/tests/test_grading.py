from fractions import Fraction

import pytest
from sums import find_sums, first_mistake, is_right


def one(text):
    [found] = find_sums(text)
    return found


@pytest.mark.parametrize(
    ("text", "correct"),
    [
        ("2+3*4=14", 14),
        ("(2 + 3) * 4 = 20", 20),
        ("2 × 3 ÷ 4 = 1.5", Fraction(3, 2)),
        ("10 − 3 − 2 = 5", 5),
        ("2 x 3 = 6", 6),
        ("1,250.50 + 1 = 1,251.50", Fraction("1251.5")),
        ("$20 - $5.5 = $14.5", Fraction("14.5")),
        ("-3 + 5 = 2", 2),
        ("3 * -2 = -6", -6),
        ("((1 + 1) * (2 + 2)) / 4 = 2", 2),
        ("1 / 3 ≈ 0.33", Fraction(1, 3)),
        ("7 / 2 = about 3.5", Fraction(7, 2)),
    ],
)
def test_right_calculations(text, correct):
    found = one(f"So {text} apples, I think.")
    assert found.text == text
    assert found.correct == correct
    assert is_right(found)


@pytest.mark.parametrize(
    ("text", "right"),
    [
        ("10 / 3 = 3.33", True),
        ("10 / 3 = 3.34", False),
        ("10 / 3 = 3", True),
        ("10 / 3 = 4", False),
        ("5 / 2 = 3", True),
        ("5 / 2 = 2", True),
        ("0.1 + 0.2 = 0.3", True),
        ("0.1 + 0.2 = 0.30", True),
        ("1,000 * 3 = 3,001", False),
        ("2 - 5 = 3", False),
    ],
)
def test_rounding(text, right):
    assert is_right(one(text)) == right


def test_what_cannot_be_calculated():
    for text in ("5 / 0 = 0", "(2 + 3 = 5", "2 + 3) = 5", "5 / (2 - 2) = 1"):
        found = one(text)
        assert found.correct is None
        assert not is_right(found)


def test_what_is_no_calculation():
    for text in ("x = 5", "The price = 20", "2031-05-01", "3 + 4", "a7 + 1 = 8", "1 + 2\n= 3", "4 = 4", "see 3 - 5 below"):
        assert find_sums(text) == [], text


def test_a_chain():
    found = find_sums("Then 12 + 3 = 15 * 2 = 30 - 1 = 28.")
    assert [sum.text for sum in found] == ["12 + 3 = 15", "15 * 2 = 30", "30 - 1 = 28"]
    assert [is_right(sum) for sum in found] == [True, True, False]


def test_the_first_mistake():
    assert first_mistake("1 + 1 = 2 and 2 + 2 = 4") is None
    assert first_mistake("nothing") is None
    assert first_mistake("1 + 1 = 2, 2 + 2 = 5, 3 + 3 = 7").text == "2 + 2 = 5"


def test_the_claimed_number():
    assert one("5 - 9 = − $4,000.10 today").claimed.replace("−", "-") == "-4,000.10"
