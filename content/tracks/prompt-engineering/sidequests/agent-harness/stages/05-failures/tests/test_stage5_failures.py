"""Stage 5 contract: failure modes seen in the records, and fallbacks that keep answering."""

import pytest

from harness import Fallbacks, failure_modes, failure_rates


def record(version="v1", stop_reason="end_turn", output="Done.", **extra):
    return {"version": version, "stop_reason": stop_reason, "output": output, **extra}


def test_each_failure_has_a_signal():
    assert failure_modes(record()) == []
    assert failure_modes(record(stop_reason="max_tokens", output='{"total": 4')) == ["truncation"]
    assert failure_modes(record(output="Sorry, I can't help with that.")) == ["refusal"]
    assert failure_modes(record(stop_reason="refusal", output="")) == ["refusal"]
    assert failure_modes(record(parse_ok=False)) == ["format"]
    assert failure_modes(record(output="")) == ["empty"]
    calls = [{"name": "search", "input": {"q": "x"}}] * 3 + [{"name": "read", "input": {}}]
    assert failure_modes(record(tool_calls=calls, tool_errors=1)) == ["loop"]
    assert failure_modes(record(tool_calls=calls[:2] + calls[3:], tool_errors=2)) == ["tool errors"]
    assert failure_modes(record(tool_calls=calls[:2] + calls[3:], tool_errors=1)) == []


def test_rates_per_prompt_version():
    records = [record("v2", parse_ok=False), record("v2"), record("v2", stop_reason="max_tokens", parse_ok=False),
               record("v1"), record("v1", output="I am unable to do that")]
    assert failure_rates(records) == {
        "v1": {"runs": 2, "refusal": 0.5},
        "v2": {"runs": 3, "format": 0.667, "truncation": 0.333},
    }


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def valid(answer):
    return [] if isinstance(answer, dict) and "total" in answer else ["missing field total"]


def test_the_first_valid_answer_wins_and_errors_are_passed_on():
    seen = []

    def primary(request, errors):
        return {"sum": 4}

    def retry(request, errors):
        seen.append(list(errors))
        return {"total": 4}

    fallbacks = Fallbacks([("primary", primary), ("retry", retry)], valid, {"total": None}, now=Clock())
    assert fallbacks.run("2+2") == ({"total": 4}, ["primary: invalid (missing field total)", "retry: ok"])
    assert seen == [["missing field total"]]


def test_when_everything_fails_the_degraded_answer_is_given():
    def down(request, errors):
        raise TimeoutError("provider timed out")

    fallbacks = Fallbacks([("primary", down), ("backup", lambda r, e: "not json")], valid, {"total": None}, now=Clock())
    assert fallbacks.run("x") == ({"total": None}, [
        "primary: error (provider timed out)", "backup: invalid (missing field total)", "degraded"])


def test_a_failing_step_is_skipped_until_its_cooldown_ends():
    clock = Clock()
    calls = []
    healthy = {"value": False}

    def primary(request, errors):
        calls.append(clock.t)
        if not healthy["value"]:
            raise ConnectionError("503")
        return {"total": 1}

    fallbacks = Fallbacks([("primary", primary), ("backup", lambda r, e: {"total": 2})], valid, None,
                          threshold=2, cooldown=30, now=clock)
    for t in (0, 1, 2, 3):
        clock.t = t
        answer, path = fallbacks.run("x")
        assert answer == {"total": 2}
    assert calls == [0, 1]
    assert path == ["primary: circuit open", "backup: ok"]
    clock.t = 31
    healthy["value"] = True
    assert fallbacks.run("x") == ({"total": 1}, ["primary: ok"])
    healthy["value"] = False
    clock.t = 32
    assert fallbacks.run("x")[1] == ["primary: error (503)", "backup: ok"]
    clock.t = 33
    assert fallbacks.run("x")[1] == ["primary: error (503)", "backup: ok"]
    clock.t = 34
    assert fallbacks.run("x")[1] == ["primary: circuit open", "backup: ok"]


def test_a_half_open_step_that_fails_again_opens_at_once():
    clock = Clock()

    def down(request, errors):
        raise ConnectionError("503")

    fallbacks = Fallbacks([("primary", down)], valid, "sorry", threshold=3, cooldown=10, now=clock)
    for _ in range(3):
        fallbacks.run("x")
    assert fallbacks.run("x")[1] == ["primary: circuit open", "degraded"]
    clock.t = 10
    assert fallbacks.run("x")[1] == ["primary: error (503)", "degraded"]
    assert fallbacks.run("x")[1] == ["primary: circuit open", "degraded"]
    with pytest.raises(TypeError):
        Fallbacks([], valid)
