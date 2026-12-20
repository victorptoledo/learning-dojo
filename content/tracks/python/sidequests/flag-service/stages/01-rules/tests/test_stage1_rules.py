"""Stage 1 contract: rules, rollouts and decisions."""

from collections import Counter

import pytest

from flagship.rules import Decision, Flag, Rule, bucket, evaluate

CHECKOUT = Flag(
    key="new-checkout",
    variants={"on": True, "off": False},
    default="off",
    rules=(
        Rule("email", "starts_with", "qa+", "on"),
        Rule("country", "in", ("BR", "PT"), "on"),
        Rule("plan", "equals", "free", "off"),
        Rule("age", "at_least", 65, "on"),
    ),
    rollout=(("on", 25), ("off", 75)),
)


def test_the_first_matching_rule_decides():
    assert evaluate(CHECKOUT, {"country": "BR", "plan": "free"}) == Decision(
        "new-checkout", "on", True, "rule 2"
    )
    assert evaluate(CHECKOUT, {"plan": "free", "user": "u1"}) == Decision(
        "new-checkout", "off", False, "rule 3"
    )
    assert evaluate(CHECKOUT, {"email": "qa+1@shop.test"}).reason == "rule 1"
    assert evaluate(CHECKOUT, {"age": 70}).reason == "rule 4"
    assert evaluate(CHECKOUT, {"age": 65}).reason == "rule 4"


def test_types_must_match_exactly():
    assert evaluate(CHECKOUT, {"age": 64}).reason == "default"
    assert evaluate(CHECKOUT, {"age": "70"}).reason == "default"
    assert evaluate(CHECKOUT, {"age": True}).reason == "default"
    assert evaluate(CHECKOUT, {"email": 5}).reason == "default"
    flag = Flag("f", {"a": 1, "b": 2}, "a", rules=(Rule("n", "equals", 1, "b"),
                                                     Rule("m", "in", (1, "x"), "b")))
    assert evaluate(flag, {"n": True}).variant == "a"
    assert evaluate(flag, {"n": 1}).variant == "b"
    assert evaluate(flag, {"m": True}).variant == "a"
    assert evaluate(flag, {"m": "x"}).variant == "b"


def test_without_a_rule_or_a_user_the_default_wins():
    assert evaluate(CHECKOUT, {}) == Decision("new-checkout", "off", False, "default")
    assert evaluate(CHECKOUT, {"user": ""}).reason == "default"
    assert evaluate(CHECKOUT, {"user": 42}).reason == "default"


def test_bucket_is_stable_and_spread():
    assert bucket("new-checkout", "u1") == bucket("new-checkout", "u1")
    assert 0 <= bucket("a", "b") < 10_000
    assert bucket("new-checkout", "u1") != bucket("other-flag", "u1") or bucket(
        "new-checkout", "u2"
    ) != bucket("other-flag", "u2")
    assert bucket("new-checkout", "alice") == 829
    assert bucket("new-checkout", "bob") == 5080


def test_rollout_follows_the_buckets():
    for user in ("alice", "bob", "carol", "dan", "erin"):
        decision = evaluate(CHECKOUT, {"user": user})
        assert decision.reason == "rollout"
        assert decision.variant == ("on" if bucket("new-checkout", user) < 2500 else "off")


def test_rollout_shares_are_close_to_the_percentages():
    counts = Counter(evaluate(CHECKOUT, {"user": f"user-{i}"}).variant for i in range(20_000))
    assert 4_700 <= counts["on"] <= 5_300


def test_a_disabled_flag_gives_its_off_variant():
    flag = Flag("dark-mode", {"on": "dark", "off": "light", "auto": "system"}, "auto",
                enabled=False, off_variant="off", rules=(Rule("user", "equals", "u1", "on"),))
    assert evaluate(flag, {"user": "u1"}) == Decision("dark-mode", "off", "light", "disabled")
    plain = Flag("plain", {"x": 1}, "x", enabled=False)
    assert evaluate(plain, {}) == Decision("plain", "x", 1, "disabled")


def test_flags_and_rules_are_immutable_values():
    with pytest.raises(AttributeError):
        CHECKOUT.default = "on"  # type: ignore[misc]
    assert Rule("a", "equals", 1, "on") == Rule("a", "equals", 1, "on")
    assert not hasattr(Rule("a", "equals", 1, "on"), "__dict__")
