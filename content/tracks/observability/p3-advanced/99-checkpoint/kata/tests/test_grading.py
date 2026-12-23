import copy
import json

import pytest
from pipeline import aggregate, bill, collapse, run, span_metrics

PRICES = {"series": 0.01, "log_gb": 2, "span_million": 5}
CALLS = "traces_span_metrics_calls_total"
BUCKET = "traces_span_metrics_duration_seconds_bucket"


def span(trace="t1", kind="SERVER", duration=0.2, status="OK", service="shop", name="POST /pay"):
    return {
        "trace_id": trace,
        "service": service,
        "name": name,
        "kind": kind,
        "duration": duration,
        "status": status,
    }


def series(name, value, **labels):
    return {"name": name, "labels": labels, "value": value}


def log(ts, msg="cache miss", level="info", **more):
    return {"ts": ts, "service": "shop", "level": level, "msg": msg, **more}


def test_span_metrics_as_a_whole():
    spans = [span(duration=0.1), span(duration=0.5), span(duration=3), span(kind="CLIENT")]
    labels = {"service": "shop", "span_name": "POST /pay", "status": "OK"}
    out = span_metrics(spans, [0.1, 1])
    assert [(s["name"], s["labels"].get("le"), s["value"]) for s in out] == [
        (CALLS, None, 3),
        (BUCKET, "+Inf", 3),
        (BUCKET, "0.1", 1),
        (BUCKET, "1", 2),
        ("traces_span_metrics_duration_seconds_sum", None, pytest.approx(3.6)),
    ]
    assert out[0]["labels"] == labels
    assert out[1]["labels"] == {**labels, "le": "+Inf"}


def test_span_metrics_split_by_service_name_and_status():
    spans = [span(), span(status="ERROR"), span(kind="CONSUMER", service="mail", name="send")]
    calls = [s["labels"] for s in span_metrics(spans, [1]) if s["name"] == CALLS]
    assert calls == [
        {"service": "mail", "span_name": "send", "status": "OK"},
        {"service": "shop", "span_name": "POST /pay", "status": "ERROR"},
        {"service": "shop", "span_name": "POST /pay", "status": "OK"},
    ]


def test_aggregate_merges_what_becomes_equal():
    before = [
        series("requests_total", 5, route="/pay", user="ana"),
        series("up", 1, user="x"),
        series("requests_total", 7, route="/cart", user="ana"),
        series("requests_total", 2, route="/pay", user="bo"),
    ]
    copy_of_before = copy.deepcopy(before)
    assert aggregate(before, "requests_total", ["user"]) == [
        series("requests_total", 7, route="/pay"),
        series("up", 1, user="x"),
        series("requests_total", 7, route="/cart"),
    ]
    assert before == copy_of_before


def test_aggregate_can_take_the_extremes():
    ages = [series("age", 3, pod="a"), series("age", 90, pod="b")]
    assert aggregate(ages, "age", ["pod"], "max") == [series("age", 90)]
    assert aggregate(ages, "age", ["pod"], "min") == [series("age", 3)]
    with pytest.raises(ValueError):
        aggregate(ages, "age", ["pod"], "avg")


def test_collapse_counts_repeats_within_the_window():
    events = [log(0, key="a"), log(5, "started"), log(9.9, key="b"), log(10, key="c"), log(12)]
    assert collapse(events, 10) == [
        log(0, key="a", count=2, last_ts=9.9),
        log(5, "started", count=1, last_ts=5),
        log(10, key="c", count=2, last_ts=12),
    ]
    assert events[0] == log(0, key="a")


def test_collapse_leaves_errors_alone():
    events = [log(0, "boom", "error"), log(1, "boom", "error")]
    assert collapse(events, 10) == events


def test_collapse_with_other_keys():
    events = [log(0, route="/a"), log(1, route="/b"), log(2, route="/a")]
    assert [line["count"] for line in collapse(events, 10, ("msg", "route"))] == [2, 1]
    assert [line["count"] for line in collapse(events, 10, ("missing",))] == [3]


def test_bill_measures_bytes_and_not_characters():
    event = log(0, "ação")
    costs = bill([series("a", 1)] * 3, [event], [span()] * 4, PRICES)
    size = len(json.dumps(event, ensure_ascii=False)) + 2 + 1
    assert costs["metrics"] == pytest.approx(0.03)
    assert costs["logs"] == pytest.approx(size * 2 / 10**9)
    assert costs["traces"] == pytest.approx(20 / 10**6)
    assert costs["total"] == pytest.approx(costs["metrics"] + costs["logs"] + costs["traces"])


@pytest.fixture
def telemetry():
    spans = []
    for number in range(50):
        status = "ERROR" if number == 7 else "OK"
        spans.append(span(f"t{number}", status=status))
        spans.append(span(f"t{number}", kind="CLIENT", service="shop", name="bank"))
    return {
        "series": [series("requests_total", 1, user=f"u{n}") for n in range(200)]
        + [series("age", n, pod=str(n)) for n in range(3)],
        "logs": [log(n, "healthz") for n in range(100)]
        + [log(100 + n / 100) for n in range(100)]
        + [log(200, "healthz", "error")],
        "spans": spans,
    }


@pytest.fixture
def plan():
    return {
        "bounds": [1],
        "aggregate": [("requests_total", ["user"], "sum"), ("age", ["pod"], "max")],
        "log_window": 60,
        "drop_logs": lambda event: event["msg"] == "healthz",
        "keep_trace": lambda spans: any(one["status"] == "ERROR" for one in spans),
    }


def test_run_keeps_the_numbers_of_the_dashboards(telemetry, plan):
    out = run(telemetry, plan, PRICES)["telemetry"]
    assert out["series"][:2] == [series("requests_total", 200), series("age", 2)]
    calls = {s["labels"]["status"]: s["value"] for s in out["series"] if s["name"] == CALLS}
    assert calls == {"OK": 49, "ERROR": 1}


def test_run_keeps_whole_traces_and_every_error(telemetry, plan):
    out = run(telemetry, plan, PRICES)["telemetry"]
    assert out["spans"] == [one for one in telemetry["spans"] if one["trace_id"] == "t7"]
    assert out["logs"] == [log(100.0, count=100, last_ts=100.99), log(200, "healthz", "error")]


def test_run_reports_both_bills(telemetry, plan):
    original = copy.deepcopy(telemetry)
    result = run(telemetry, plan, PRICES)
    assert telemetry == original
    assert result["before"] == bill(original["series"], original["logs"], original["spans"], PRICES)
    after = result["telemetry"]
    assert result["after"] == bill(after["series"], after["logs"], after["spans"], PRICES)
    assert result["after"]["total"] < result["before"]["total"] / 10
