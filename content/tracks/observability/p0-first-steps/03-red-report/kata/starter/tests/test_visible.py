from report import parse, percentile


def test_parse_reads_one_event_per_line():
    line = '{"route": "/pay", "status": 200, "duration_ms": 48.5}'
    assert parse([line]) == ([{"route": "/pay", "status": 200, "duration_ms": 48.5}], 0)


def test_median_of_five():
    assert percentile([5, 1, 4, 2, 3], 50) == 3
