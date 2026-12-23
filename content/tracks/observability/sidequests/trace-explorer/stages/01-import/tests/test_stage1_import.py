import pytest
from traces import load, tree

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


def shape(documents):
    [spans] = load(documents).values()
    return [(depth, span.span_id[0]) for depth, span in tree(spans)]


def test_stage1_one_span():
    pairs = [
        ("route", {"stringValue": "/pay"}),
        ("code", {"intValue": "502"}),
        ("ratio", {"doubleValue": 1}),
        ("retry", {"boolValue": False}),
        ("tags", {"arrayValue": {"values": [{"stringValue": "a"}, {"intValue": "2"}]}}),
        ("more", {"kvlistValue": {"values": [{"key": "x", "value": {"intValue": "1"}}]}}),
        ("none", {"arrayValue": {}}),
    ]
    attributes = [{"key": key, "value": value} for key, value in pairs]
    extra = {"kind": 2, "status": {"code": 2}, "attributes": attributes, "parentSpanId": ""}
    traces = load([document(shop=[raw("A", None, 0, 250, "POST /pay", **extra)])])
    [span] = traces["ab" * 16]
    assert (span.trace_id, span.span_id, span.parent_id) == ("ab" * 16, "a" * 16, None)
    assert (span.service, span.name, span.kind, span.error) == ("shop", "POST /pay", "server", True)
    assert (span.start, span.end) == (BASE, BASE + 250_000_000)
    assert span.attributes == {
        "route": "/pay",
        "code": 502,
        "ratio": 1.0,
        "retry": False,
        "tags": ["a", 2],
        "more": {"x": 1},
        "none": [],
    }
    assert isinstance(span.attributes["code"], int)


def test_stage1_missing_parts():
    span = raw("a", None, 0, 1)
    del span["name"]
    [[loaded]] = load([{}, {"resourceSpans": [{}, {"scopeSpans": [{}, {"spans": [span]}]}]}]).values()
    assert (loaded.service, loaded.name, loaded.kind) == ("unknown_service", "", "internal")
    assert (loaded.error, loaded.attributes) == (False, {})


@pytest.mark.parametrize(("code", "error"), [(0, False), (1, False), (2, True)])
def test_stage1_status(code, error):
    [[span]] = load([document(shop=[raw("a", None, 0, 1, status={"code": code})])]).values()
    assert span.error is error


def test_stage1_nanoseconds_are_exact():
    span = raw("a", None, 0, 1, startTimeUnixNano="1796119200000000001")
    [[loaded]] = load([document(shop=[span])]).values()
    assert loaded.start == 1796119200000000001


def test_stage1_traces_from_several_documents_without_duplicates():
    other = {**raw("a", None, 0, 1), "traceId": "CD" * 16}
    documents = [
        document(bank=[raw("b", "a", 5, 9, "first")]),
        document(shop=[raw("a", None, 0, 10), raw("b", "a", 5, 9, "again")], web=[other]),
    ]
    traces = load(documents)
    assert set(traces) == {"ab" * 16, "cd" * 16}
    assert [(s.service, s.name) for s in traces["ab" * 16]] == [("shop", "work"), ("bank", "first")]


def test_stage1_tree_in_order():
    spans = [
        raw("d", "c", 7, 8),
        raw("c", "a", 6, 9),
        raw("f", "a", 1, 2),
        raw("b", "a", 1, 5),
        raw("a", None, 0, 10),
        raw("e", "b", 2, 3),
    ]
    expected = [(0, "a"), (1, "b"), (2, "e"), (1, "f"), (1, "c"), (2, "d")]
    assert shape([document(shop=spans)]) == expected


def test_stage1_orphans_are_kept_as_roots():
    spans = [raw("a", None, 0, 10), raw("c", "9", 3, 5), raw("d", "c", 4, 5)]
    assert shape([document(shop=spans)]) == [(0, "a"), (0, "c"), (1, "d")]


def test_stage1_a_very_deep_trace():
    count = 5000
    spans = []
    for level in range(count):
        span = {**raw("a", None, level, 2 * count - level), "spanId": f"{level + 1:016x}"}
        if level:
            span["parentSpanId"] = f"{level:016x}"
        spans.append(span)
    [loaded] = load([document(shop=spans)]).values()
    assert [depth for depth, _ in tree(loaded)] == list(range(count))
