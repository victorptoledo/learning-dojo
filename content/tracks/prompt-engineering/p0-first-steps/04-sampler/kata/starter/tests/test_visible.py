import math

import pytest

from sampling import softmax, top_k


def test_softmax_two_tokens():
    assert softmax({"yes": 1.0, "no": 0.0}) == pytest.approx(
        {"yes": math.e / (math.e + 1), "no": 1 / (math.e + 1)}
    )


def test_top_k_two():
    assert top_k(
        {"cat": 0.5, "dog": 0.25, "fish": 0.15, "eel": 0.1}, 2
    ) == pytest.approx({"cat": 2 / 3, "dog": 1 / 3})
