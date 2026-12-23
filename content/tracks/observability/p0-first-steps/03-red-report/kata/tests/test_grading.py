import pytest
from report import parse, percentile, red, worst

LESSON = [40, 40, 45, 45, 50, 50, 50, 55, 60, 4000]


def event(route, status=200, duration_ms=10):
    return {"route": route, "status": status, "duration_ms": duration_ms}


def test_parse_ignores_blank_lines_and_counts_broken_ones():
    lines = ['{"route": "/a", "status": 200, "duration_ms": 1}', "", "  \n", "{oops", "[1, 2]", "7"]
    events, skipped = parse(lines)
    assert events == [event("/a", duration_ms=1)]
    assert skipped == 3


def test_parse_skips_events_without_a_needed_field():
    events, skipped = parse(['{"route": "/a", "status": 200}', '{"status": 1, "duration_ms": 2}'])
    assert (events, skipped) == ([], 2)


def test_percentiles_of_the_lesson():
    assert [percentile(LESSON, p) for p in (50, 90, 91, 99, 100)] == [50, 60, 4000, 4000, 4000]


def test_percentile_zero_is_the_smallest_value():
    assert percentile([3, 1, 2], 0) == 1


def test_percentile_leaves_the_list_alone():
    values = [3, 1, 2]
    percentile(values, 50)
    assert values == [3, 1, 2]


@pytest.mark.parametrize(("values", "p"), [([], 50), ([1], -1), ([1], 101)])
def test_percentile_rejects_nonsense(values, p):
    with pytest.raises(ValueError):
        percentile(values, p)


def test_red_shows_what_the_mean_hides():
    numbers = red([event("/pay", duration_ms=d) for d in LESSON], 5)["/pay"]
    assert numbers == {
        "rate": 2,
        "error_ratio": 0,
        "mean_ms": 443.5,
        "p50_ms": 50,
        "p99_ms": 4000,
    }


def test_red_counts_only_server_errors_per_route():
    events = [event("/a", 500), event("/a", 404), event("/a"), event("/a", 503), event("/b", 404)]
    report = red(events, 60)
    assert report["/a"]["error_ratio"] == 0.5
    assert report["/b"]["error_ratio"] == 0
    assert list(report) == ["/a", "/b"]


def test_worst_orders_by_errors_then_tail_then_name():
    def row(errors, p99):
        return {"error_ratio": errors, "p99_ms": p99}

    report = {
        "/z": row(0, 900),
        "/fine": row(0.01, 300),
        "/errors": row(0.2, 5),
        "/b": row(0, 2000),
        "/a": row(0, 900),
    }
    assert worst(report, 300) == ["/errors", "/b", "/a", "/z"]
