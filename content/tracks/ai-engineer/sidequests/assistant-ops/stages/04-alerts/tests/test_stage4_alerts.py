"""Stage 4 contract: metrics per route and alerts on what users would feel."""

from assistant import alerts, percentile, summarize, tenant_costs


def rec(route="answer", status="ok", latency=800, tenant="acme", cost=0.01, **extra):
    return {"route": route, "status": status, "latency_ms": latency, "tenant": tenant, "cost": cost, **extra}


def test_nearest_rank_percentiles():
    values = list(range(1, 101))
    assert percentile(values, 50) == 50
    assert percentile(values, 95) == 95
    assert percentile([7], 99) == 7
    assert percentile([30, 10, 20], 50) == 20
    assert percentile([], 50) is None


def test_the_summary_per_route():
    records = [
        rec(latency=100, cached=True, feedback=1),
        rec(latency=200, status="429"),
        rec(latency=300, status="refused", feedback=-1),
        rec(latency=400, fallback=True, feedback=-1),
        rec(route="extract", latency=50, cost=0.001),
    ]
    s = summarize(records)
    assert list(s) == ["answer", "extract"]
    assert s["answer"] == {
        "requests": 4,
        "error_rate": 0.25,
        "refusal_rate": 0.25,
        "p50_ms": 200,
        "p95_ms": 400,
        "fallback_rate": 0.25,
        "cache_hit_rate": 0.25,
        "cost": 0.04,
        "thumbs_down_rate": 0.667,
    }
    assert s["extract"]["thumbs_down_rate"] is None


def test_costs_per_tenant():
    assert tenant_costs([rec(tenant="b", cost=0.5), rec(tenant="a", cost=0.25), rec(tenant="b", cost=0.25)]) == {
        "a": 0.25,
        "b": 0.75,
    }


BASELINE = [rec(latency=1000 + i, feedback=1 if i % 10 else -1) for i in range(40)]


def test_a_quiet_day_raises_nothing():
    assert alerts(BASELINE, BASELINE) == []


def test_errors_latency_and_feedback_are_alerted():
    current = (
        [rec(latency=2000, feedback=-1 if i % 4 == 0 else 1) for i in range(36)]
        + [rec(status="5xx", latency=2000) for _ in range(4)]
    )
    assert alerts(current, BASELINE) == [
        "answer: error rate 10.0% > 5.0%",
        "answer: p95 latency 2000 ms > 1.5 x 1037 ms",
        "answer: thumbs down 25.0%, was 10.0%",
    ]


def test_small_samples_do_not_alert():
    current = [rec(status="5xx", latency=9000) for _ in range(19)]
    assert alerts(current, BASELINE) == []


def test_a_tenant_spending_ten_times_more_is_flagged():
    current = BASELINE + [rec(tenant="tiny", cost=0.5)]
    baseline = BASELINE + [rec(tenant="tiny", cost=0.04)]
    assert alerts(current, baseline) == ["tenant tiny: cost 0.50 > 10 x 0.04"]
