"""Stage 2 contract: running a plan with retries, backoff and failures that stop downstream work."""

from datetime import date

from assets import Asset, Platform, run, summarize

TODAY = date(2026, 3, 3)
START = date(2026, 3, 1)


def platform():
    return Platform(
        [
            Asset("raw", daily_from=START),
            Asset("clean", ["raw"], daily_from=START),
            Asset("report", ["clean"]),
            Asset("dim"),
        ]
    )


def test_everything_succeeds():
    p, state = platform(), {}
    calls = []
    results, clock = run(
        p,
        p.plan(state, TODAY),
        lambda a, part, n: calls.append((a, part)) or True,
        state,
        TODAY,
    )
    assert [r["status"] for r in results] == ["success"] * 6
    assert calls[0] == ("dim", None) and calls[-1] == ("report", None)
    assert clock == 6
    assert state[("report", None)] == 6
    assert p.plan(state, TODAY) == []


def test_retries_with_exponential_backoff():
    p, state = platform(), {}
    attempts = {"dim": 3}

    def flaky(asset, part, attempt):
        return attempt >= attempts.get(asset, 1)

    results, clock = run(p, [("dim", None)], flaky, state, TODAY, backoff=60)
    assert results == [
        {"asset": "dim", "partition": None, "status": "success", "attempts": 3}
    ]
    assert clock == 1 + 60 + 1 + 120 + 1
    assert state == {("dim", None): clock}


def test_an_exception_is_a_failed_attempt():
    p = platform()

    def boom(asset, part, attempt):
        raise RuntimeError("warehouse unavailable")

    results, clock = run(
        p, [("dim", None)], boom, {}, TODAY, clock=10, max_retries=1, backoff=5
    )
    assert results[0]["status"] == "failed" and results[0]["attempts"] == 2
    assert clock == 10 + 1 + 5 + 1


def test_a_failure_skips_only_what_depends_on_it():
    p, state = platform(), {}

    def fails_on_day_two(asset, part, attempt):
        return not (asset == "raw" and part == "2026-03-02")

    results, _ = run(
        p, p.plan(state, TODAY), fails_on_day_two, state, TODAY, max_retries=0
    )
    by_key = {(r["asset"], r["partition"]): r["status"] for r in results}
    assert by_key == {
        ("dim", None): "success",
        ("raw", "2026-03-01"): "success",
        ("raw", "2026-03-02"): "failed",
        ("clean", "2026-03-01"): "success",
        ("clean", "2026-03-02"): "upstream_failed",
        ("report", None): "upstream_failed",
    }
    assert p.plan(state, TODAY) == [
        ("raw", "2026-03-02"),
        ("clean", "2026-03-02"),
        ("report", None),
    ]


def test_summarize():
    results = [
        {"status": "success", "attempts": 1},
        {"status": "success", "attempts": 3},
        {"status": "failed", "attempts": 3},
        {"status": "upstream_failed", "attempts": 0},
    ]
    assert summarize(results) == {
        "success": 2,
        "failed": 1,
        "upstream_failed": 1,
        "retries": 4,
    }
