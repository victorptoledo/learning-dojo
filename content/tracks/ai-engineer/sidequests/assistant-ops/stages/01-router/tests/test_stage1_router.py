"""Stage 1 contract: the small model first, the large one when it is needed."""

from assistant import Reply, answer, compare, cost, route


def small(text):
    return Reply("ok: " + text if "hard" not in text else "?", 1000, 200)


def large(text):
    return Reply("ok: " + text, 1000, 300)


MODELS = {"small": small, "large": large}


def classifier(text):
    return 0.9 if "contract" in text else 0.1


def valid(text):
    return text.startswith("ok:")


def test_cost_per_model():
    assert cost("small", Reply("", 1_000_000, 0)) == 1.0
    assert cost("large", Reply("", 1000, 300)) == 0.0125
    assert cost("small", Reply("", 1000, 200)) == 0.002


def test_rules_come_before_the_classifier():
    assert route("reset my password", classifier) == "small"
    assert route("review this contract", classifier) == "large"
    assert route("x" * 2001, classifier) == "large"
    assert route("x" * 2000, classifier) == "small"
    assert route("why does ```print(1)``` fail", classifier) == "large"
    assert route("borderline", lambda t: 0.5) == "large"


def test_a_small_answer_that_fails_validation_escalates():
    outcome = answer("a hard one", MODELS, classifier, valid)
    assert outcome.text == "ok: a hard one"
    assert outcome.route == "small"
    assert outcome.escalated
    assert outcome.cost == 0.002 + 0.0125


def test_a_good_small_answer_is_kept():
    outcome = answer("easy", MODELS, classifier, valid)
    assert (outcome.text, outcome.route, outcome.escalated, outcome.cost) == ("ok: easy", "small", False, 0.002)
    big = answer("a contract", MODELS, classifier, valid)
    assert (big.route, big.escalated, big.cost) == ("large", False, 0.0125)


def test_the_comparison_shows_what_routing_saves():
    texts = ["easy"] * 6 + ["a hard one", "a hard one", "a contract", "a contract"]
    report = compare(texts, MODELS, classifier, valid)
    assert report == {
        "requests": 10,
        "small": 8,
        "escalated": 2,
        "valid": 10,
        "cost": round(8 * 0.002 + 4 * 0.0125, 6),
        "all_large_cost": 0.125,
        "saving": round(1 - 0.066 / 0.125, 3),
    }


def test_an_empty_comparison():
    assert compare([], MODELS, classifier, valid)["saving"] == 0.0
