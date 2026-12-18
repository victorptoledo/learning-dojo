"""Stage 2 contract: a candidate model answers in the shadow and is graded against the primary."""

import pytest

from migration import ShadowReport, ShadowRunner, wilson_lower


def test_wilson_lower_bound():
    assert wilson_lower(0, 0) == 0.0
    assert wilson_lower(9, 10) == 0.5958
    assert wilson_lower(90, 100) == 0.8256
    assert wilson_lower(900, 1000) == 0.8798
    assert wilson_lower(50, 100) == 0.4038


def by_length(request, primary, candidate):
    if len(candidate) > len(primary):
        return "win"
    if len(candidate) < len(primary):
        return "loss"
    return "tie"


def test_users_always_get_the_primary_reply():
    runner = ShadowRunner(
        lambda r: f"primary:{r}", lambda r: f"candidate says {r}", by_length
    )
    assert runner.handle("hi") == "primary:hi"


def test_the_report_counts_verdicts():
    replies = iter(["longer answer", "x", "same", "a much longer answer"])
    runner = ShadowRunner(lambda r: "same", lambda r: next(replies), by_length)
    for request in "abcd":
        runner.handle(request)
    assert runner.report() == ShadowReport(
        requests=4,
        wins=2,
        losses=1,
        ties=1,
        candidate_errors=0,
        win_rate=0.6667,
        win_rate_lower=0.2077,
    )


def test_candidate_failures_are_counted_and_hidden_from_users():
    def flaky(request):
        if request == "boom":
            raise TimeoutError("candidate timed out")
        return "ok!"

    runner = ShadowRunner(lambda r: "ok", flaky, by_length)
    assert runner.handle("boom") == "ok"
    assert runner.handle("fine") == "ok"
    report = runner.report()
    assert (report.requests, report.candidate_errors, report.wins) == (2, 1, 1)


def test_primary_failures_are_not_hidden():
    def broken(request):
        raise RuntimeError("primary down")

    runner = ShadowRunner(broken, lambda r: "x", by_length)
    with pytest.raises(RuntimeError):
        runner.handle("a")


def test_no_decided_comparisons():
    runner = ShadowRunner(lambda r: "a", lambda r: "b", by_length)
    runner.handle("q")
    report = runner.report()
    assert (report.ties, report.win_rate, report.win_rate_lower) == (1, 0.0, 0.0)


def test_a_grader_answer_must_be_win_loss_or_tie():
    runner = ShadowRunner(lambda r: "a", lambda r: "b", lambda *_: "better")
    with pytest.raises(ValueError):
        runner.handle("q")
