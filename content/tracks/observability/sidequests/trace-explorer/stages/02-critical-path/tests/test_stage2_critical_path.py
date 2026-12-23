from traces import blame, critical_path, load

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


def loaded(**services):
    [spans] = load([document(**services)]).values()
    return spans


def path(*spans):
    """The critical path as (letter, start, end) in milliseconds."""
    found = critical_path(loaded(shop=spans))
    return [(s.span_id[0], (a - BASE) / 1e6, (b - BASE) / 1e6) for s, a, b in found]


def test_stage2_one_after_another():
    spans = [raw("a", None, 0, 10), raw("b", "a", 1, 4), raw("c", "a", 5, 9), raw("d", "c", 6, 7)]
    assert path(*spans) == [
        ("a", 0, 1),
        ("b", 1, 4),
        ("a", 4, 5),
        ("c", 5, 6),
        ("d", 6, 7),
        ("c", 7, 9),
        ("a", 9, 10),
    ]


def test_stage2_of_parallel_children_the_last_counts():
    spans = [raw("a", None, 0, 16), raw("b", "a", 4, 8), raw("c", "a", 2, 14), raw("d", "b", 5, 7)]
    assert path(*spans) == [("a", 0, 2), ("c", 2, 14), ("a", 14, 16)]


def test_stage2_a_sibling_still_running_is_left_out():
    spans = [raw("a", None, 0, 20), raw("b", "a", 3, 12), raw("c", "a", 10, 18), raw("d", "a", 1, 10)]
    assert path(*spans) == [("a", 0, 1), ("d", 1, 10), ("c", 10, 18), ("a", 18, 20)]


def test_stage2_work_after_the_answer_is_ignored():
    spans = [raw("a", None, 0, 10), raw("b", "a", 2, 30), raw("c", "a", 3, 6)]
    assert path(*spans) == [("a", 0, 3), ("c", 3, 6), ("a", 6, 10)]


def test_stage2_a_child_that_starts_too_early():
    spans = [raw("a", None, 10, 20), raw("b", "a", 5, 15), raw("c", "b", 6, 12), raw("d", "a", 1, 9)]
    assert path(*spans) == [("c", 10, 12), ("b", 12, 15), ("a", 15, 20)]


def test_stage2_equal_ends_and_empty_spans():
    spans = [raw("a", None, 0, 10), raw("b", "a", 1, 10), raw("c", "a", 4, 10), raw("d", "a", 2, 2)]
    assert path(*spans) == [("a", 0, 4), ("c", 4, 10)]
    assert critical_path([]) == []


def test_stage2_starts_at_the_longest_root():
    spans = [raw("b", "9", 0, 3), raw("a", None, 2, 12), raw("c", "8", 11, 14)]
    assert path(*spans) == [("a", 2, 12)]


def test_stage2_covers_the_whole_root():
    spans = [raw("a", None, 0, 1000)]
    for number in range(1, 200):
        start = number * 37 % 900
        spans.append(
            {
                **raw("a", "a", start, start + number * 53 % 160),
                "spanId": f"{number:016x}",
                "parentSpanId": "a" * 16 if number < 9 else f"{number // 9:016x}",
            }
        )
    found = critical_path(loaded(shop=spans))
    assert found[0][1] == BASE
    assert found[-1][2] == BASE + 1_000_000_000
    assert all(one[2] == two[1] for one, two in zip(found, found[1:], strict=False))


def test_stage2_blame():
    one = loaded(shop=[raw("a", None, 0, 10, "pay")], bank=[raw("b", "a", 1, 8, "charge")])
    two = loaded(shop=[raw("a", None, 0, 4, "pay"), raw("b", "a", 1, 2, "read")])
    assert blame([one, two]) == [
        {"service": "bank", "name": "charge", "ms": 7.0, "share": 0.5},
        {"service": "shop", "name": "pay", "ms": 6.0, "share": 0.429},
        {"service": "shop", "name": "read", "ms": 1.0, "share": 0.071},
    ]
    assert blame([]) == []
