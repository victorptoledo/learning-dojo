import math
import random
from collections import Counter

import pytest

from sampling import apply_penalties, greedy, next_token, sample, softmax, top_k, top_p

LOGITS = {"cat": 2.0, "dog": 1.0, "fish": 0.0, "eel": -1.0}


class Fixed(random.Random):
    """A generator whose random() returns the given draws in order."""

    def __init__(self, *draws: float):
        super().__init__(0)
        self.draws = list(draws)

    def random(self) -> float:
        return self.draws.pop(0)


def approx(expected: dict[str, float]):
    return pytest.approx(expected, abs=1e-9)


# ---- softmax and temperature ------------------------------------------------------------


def test_softmax_at_temperature_one():
    total = sum(math.exp(v) for v in LOGITS.values())
    assert softmax(LOGITS) == approx(
        {t: math.exp(v) / total for t, v in LOGITS.items()}
    )


def test_softmax_adds_up_to_one_and_keeps_every_token():
    probs = softmax(LOGITS, 0.7)
    assert set(probs) == set(LOGITS) and sum(probs.values()) == pytest.approx(1.0)


def test_low_temperature_sharpens_and_high_flattens():
    assert (
        softmax(LOGITS, 0.2)["cat"]
        > softmax(LOGITS)["cat"]
        > softmax(LOGITS, 5.0)["cat"]
    )
    assert softmax(LOGITS, 1000.0)["eel"] == pytest.approx(0.25, abs=1e-3)


def test_temperature_two_halves_the_logits():
    assert softmax(LOGITS, 2.0) == approx(
        softmax({t: v / 2 for t, v in LOGITS.items()})
    )


def test_softmax_survives_huge_logits():
    assert softmax({"a": 1000.0, "b": 999.0}) == approx(
        {"a": 1 / (1 + math.exp(-1)), "b": 1 / (1 + math.exp(1))}
    )


@pytest.mark.parametrize("temperature", [0, -0.5])
def test_softmax_rejects_a_temperature_not_above_zero(temperature):
    with pytest.raises(ValueError):
        softmax(LOGITS, temperature)


def test_greedy_takes_the_highest_logit():
    assert greedy(LOGITS) == "cat"
    assert greedy({"b": 1.0, "a": 1.0, "c": 0.5}) == "a"


# ---- top-k and top-p --------------------------------------------------------------------

PROBS = {"cat": 0.5, "dog": 0.25, "fish": 0.15, "eel": 0.1}


def test_top_k_keeps_the_k_most_likely_renormalised():
    assert top_k(PROBS, 2) == approx({"cat": 2 / 3, "dog": 1 / 3})


def test_top_k_one_is_greedy_and_large_k_keeps_all():
    assert top_k(PROBS, 1) == approx({"cat": 1.0})
    assert top_k(PROBS, 10) == approx(PROBS)


def test_top_k_breaks_ties_alphabetically():
    assert set(top_k({"b": 0.4, "a": 0.4, "c": 0.2}, 1)) == {"a"}


def test_top_k_rejects_k_below_one():
    with pytest.raises(ValueError):
        top_k(PROBS, 0)


def test_top_p_keeps_the_nucleus():
    assert top_p(PROBS, 0.7) == approx({"cat": 0.5 / 0.75, "dog": 0.25 / 0.75})


def test_top_p_stops_as_soon_as_the_mass_is_reached():
    assert top_p(PROBS, 0.75) == approx({"cat": 0.5 / 0.75, "dog": 0.25 / 0.75})
    assert top_p(PROBS, 0.76) == approx(
        {"cat": 0.5 / 0.9, "dog": 0.25 / 0.9, "fish": 0.15 / 0.9}
    )


def test_top_p_keeps_at_least_one_token_and_all_at_one():
    assert top_p(PROBS, 0.01) == approx({"cat": 1.0})
    assert top_p(PROBS, 1.0) == approx(PROBS)


@pytest.mark.parametrize("p", [0, -0.1, 1.5])
def test_top_p_rejects_p_out_of_range(p):
    with pytest.raises(ValueError):
        top_p(PROBS, p)


# ---- penalties --------------------------------------------------------------------------


def test_presence_penalty_lowers_used_tokens_once():
    assert apply_penalties(LOGITS, ["dog", "dog", "eel"], presence=0.5) == approx(
        {"cat": 2.0, "dog": 0.5, "fish": 0.0, "eel": -1.5}
    )


def test_frequency_penalty_grows_with_each_use():
    assert apply_penalties(LOGITS, ["dog", "dog", "eel"], frequency=0.25) == approx(
        {"cat": 2.0, "dog": 0.5, "fish": 0.0, "eel": -1.25}
    )


def test_both_penalties_add_up_and_ignore_unknown_tokens():
    assert apply_penalties(
        LOGITS, ["cat", "cow"], presence=1.0, frequency=1.0
    ) == approx({"cat": 0.0, "dog": 1.0, "fish": 0.0, "eel": -1.0})


def test_penalties_do_not_change_the_input():
    logits = dict(LOGITS)
    apply_penalties(logits, ["cat"], presence=1.0)
    assert logits == LOGITS


# ---- sampling ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "draw,token",
    [
        (0.0, "cat"),
        (0.4999, "cat"),
        (0.5, "dog"),
        (0.7499, "dog"),
        (0.75, "fish"),
        (0.9, "eel"),
        (0.99999, "eel"),
    ],
)
def test_sample_walks_the_ranked_cumulative_probabilities(draw, token):
    assert (
        sample({"eel": 0.1, "fish": 0.15, "dog": 0.25, "cat": 0.5}, Fixed(draw))
        == token
    )


def test_sample_draws_once():
    rng = Fixed(0.6, 0.1)
    assert sample(PROBS, rng) == "dog" and rng.draws == [0.1]


def test_sample_follows_the_distribution():
    rng = random.Random(7)
    counts = Counter(sample(PROBS, rng) for _ in range(20000))
    for token, p in PROBS.items():
        assert counts[token] / 20000 == pytest.approx(p, abs=0.02)


# ---- the whole pipeline -----------------------------------------------------------------


def test_temperature_zero_is_greedy_without_drawing():
    rng = Fixed()
    assert next_token(LOGITS, temperature=0, rng=rng) == "cat"


def test_next_token_applies_temperature_then_draws():
    probs = softmax(LOGITS, 0.5)
    draw = probs["cat"] + probs["dog"] / 2
    assert next_token(LOGITS, temperature=0.5, rng=Fixed(draw)) == "dog"


def test_next_token_applies_top_k():
    assert next_token(LOGITS, k=2, rng=Fixed(0.99)) == "dog"


def test_next_token_applies_top_p_after_top_k():
    # top-k 3 keeps cat, dog and fish; top-p 0.7 of those keeps cat and dog.
    probs = top_p(top_k(softmax(LOGITS), 3), 0.7)
    assert set(probs) == {"cat", "dog"}
    assert next_token(LOGITS, k=3, p=0.7, rng=Fixed(0.999)) == "dog"


def test_a_seeded_generator_repeats_itself():
    first = [
        next_token(LOGITS, temperature=1.2, p=0.95, rng=random.Random(42))
        for _ in range(5)
    ]
    again = [
        next_token(LOGITS, temperature=1.2, p=0.95, rng=random.Random(42))
        for _ in range(5)
    ]
    assert first == again
