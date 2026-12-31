import random

import pytest

from yard import evaluate, to_rpn


def rpn(text):
    return " ".join(to_rpn(text.split()))


def test_stronger_operators_go_first():
    assert rpn("1 + 2 * 3") == "1 2 3 * +"
    assert rpn("1 * 2 + 3") == "1 2 * 3 +"
    assert rpn("1 + 2 * 3 ^ 4 - 5") == "1 2 3 4 ^ * + 5 -"
    assert rpn("7") == "7"


def test_left_and_right():
    assert rpn("9 - 3 - 2") == "9 3 - 2 -"
    assert rpn("9 / 3 * 2") == "9 3 / 2 *"
    assert rpn("2 ^ 3 ^ 2") == "2 3 2 ^ ^"
    assert evaluate(to_rpn("2 ^ 3 ^ 2".split())) == 512


def test_parentheses():
    assert rpn("( 1 + 2 ) * ( 3 - 4 )") == "1 2 + 3 4 - *"
    assert rpn("9 - ( 3 - 2 )") == "9 3 2 - -"
    assert rpn("( ( 5 ) )") == "5"
    for wrong in ("( 1", "1 )", ") 1 (", "( ( 1 )"):
        with pytest.raises(ValueError):
            rpn(wrong)


def test_the_left_number_was_pushed_first():
    assert evaluate(["8", "2", "/"]) == 4
    assert evaluate(["8", "2", "-"]) == 6
    result = evaluate(["3"])
    assert result == 3 and isinstance(result, float)
    assert evaluate(["1.5", "2", "*"]) == 3


def test_expressions_without_sense():
    for wrong in (["+"], ["1", "+"], [], ["1", "2"], ["1", "2", "3", "+"]):
        with pytest.raises(ValueError):
            evaluate(wrong)
    with pytest.raises(ZeroDivisionError):
        evaluate(["1", "0", "/"])


def test_the_same_as_python():
    rng = random.Random(3)
    for _ in range(300):
        tokens = [str(rng.randint(1, 9))]
        for _ in range(rng.randint(1, 8)):
            tokens += [rng.choice("+-*/"), str(rng.randint(1, 9))]
        if len(tokens) > 3:
            tokens = ["(", *tokens[:3], ")", *tokens[3:]]
        assert evaluate(to_rpn(tokens)) == pytest.approx(eval("".join(tokens)))


def test_very_deep():
    deep = 10_000
    assert to_rpn(["("] * deep + ["1"] + [")"] * deep) == ["1"]
