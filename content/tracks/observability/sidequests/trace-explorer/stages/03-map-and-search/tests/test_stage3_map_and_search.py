from traces import load, search, service_map

BASE = 1_796_119_200_000_000_000


def raw(id, parent, start, end, name="work", **more):
    """A span as OTLP JSON writes it; times in milliseconds."""
    span = {
        "traceId": "ab" * 16,
        "spanId": id * 16,
        "name": name,
        "startTimeUnixNano": str(BASE + start * 1_000_000),
        "endTimeUnixNano": str(BASE + end * 1_000_000),
    }
    if parent:
        span["parentSpanId"] = parent * 16
    return {**span, **more}


def document(**services):
    resources = []
    for service, spans in services.items():
        about = [{"key": "service.name", "value": {"stringValue": service}}]
        resources.append({"resource": {"attributes": about}, "scopeSpans": [{"spans": spans}]})
    return {"resourceSpans": resources}


def trace(letter, **services):
    spans = document(**services)
    for resource in spans["resourceSpans"]:
        for span in resource["scopeSpans"][0]["spans"]:
            span["traceId"] = letter * 32
    return spans


def attribute(key, **value):
    return {"attributes": [{"key": key, "value": value}]}


FAILED = {"status": {"code": 2}}
TRACES = load(
    [
        trace(
            "1",
            shop=[raw("a", None, 0, 100, "pay"), raw("b", "a", 5, 10, "read")],
            bank=[raw("c", "a", 20, 90, "charge", **FAILED), raw("d", "c", 30, 40, "check")],
        ),
        trace(
            "2",
            shop=[raw("a", None, 0, 300, "pay"), raw("b", "a", 5, 250, "read")],
            bank=[raw("c", "a", 260, 270, "charge", **attribute("tries", intValue="2"))],
        ),
        trace("3", bank=[raw("c", "9", 0, 400, "charge")]),
        trace("4", shop=[raw("a", None, 0, 100, "pay", **attribute("tries", stringValue="2"))]),
    ]
)


def found(**conditions):
    return [trace_id[0] for trace_id in search(TRACES, **conditions)]


def test_stage3_map():
    assert service_map(TRACES.values()) == [
        {"from": "shop", "to": "bank", "calls": 2, "errors": 1, "p95_ms": 70.0}
    ]
    assert service_map([]) == []


def test_stage3_map_in_both_directions_with_percentile():
    calls = [raw("a", None, 0, 100)]
    calls += [{**raw("b", "a", 0, n), "spanId": f"{n:016x}"} for n in range(1, 41)]
    [spans] = load([document(web=calls[:1], api=calls[1:], db=[raw("d", "a", 0, 1)])]).values()
    back = load([document(api=[raw("a", None, 0, 9)], web=[raw("b", "a", 0, 2)])]).values()
    rows = service_map([spans, *back])
    assert [(r["from"], r["to"], r["calls"], r["p95_ms"]) for r in rows] == [
        ("api", "web", 1, 2.0),
        ("web", "api", 40, 38.0),
        ("web", "db", 1, 1.0),
    ]


def test_stage3_everything_slowest_first():
    assert found() == ["3", "2", "1", "4"]


def test_stage3_single_conditions():
    assert found(service="bank") == ["3", "2", "1"]
    assert found(name="read") == ["2", "1"]
    assert found(min_ms=300) == ["3", "2"]
    assert found(error=True) == ["1"]
    assert found(error=False) == ["3", "2", "1", "4"]
    assert found(service="nobody") == []


def test_stage3_conditions_hold_for_one_span():
    assert found(service="bank", min_ms=60) == ["3", "1"]
    assert found(service="shop", error=True) == []
    assert found(name="charge", service="bank", error=False, min_ms=5) == ["3", "2"]


def test_stage3_attributes_keep_their_type():
    assert found(where={"tries": 2}) == ["2"]
    assert found(where={"tries": "2"}) == ["4"]
    assert found(where={"tries": 2}, name="pay") == []
    assert found(where={"missing": None}) == []
