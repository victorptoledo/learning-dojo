from loglens import summarize, timeline

RECORDS = [
    {"route": "/pay", "ms": 100, "http": {"status": 200}},
    {"route": "/pay", "ms": 300, "http": {"status": 502}},
    {"route": "/cart", "ms": 20, "http": {"status": 200}},
    {"route": "/pay", "ms": "slow", "http": {"status": 200}},
    {"route": None, "ms": True},
    {"ms": 5.5},
]


def test_stage2_groups_by_size_then_name():
    assert summarize(iter(RECORDS), "route") == [
        {"group": "/pay", "count": 3},
        {"group": "(none)", "count": 2},
        {"group": "/cart", "count": 1},
    ]
    tie = [{"v": "b"}, {"v": "a"}]
    assert [row["group"] for row in summarize(tie, "v")] == ["a", "b"]


def test_stage2_nested_fields_become_text():
    assert summarize(RECORDS, "http.status") == [
        {"group": "200", "count": 3},
        {"group": "(none)", "count": 2},
        {"group": "502", "count": 1},
    ]


def test_stage2_measures_only_numbers():
    rows = {row["group"]: row for row in summarize(RECORDS, "route", "ms")}
    assert rows["/pay"] == {"group": "/pay", "count": 3, "mean": 200, "p95": 300, "max": 300}
    assert rows["(none)"] == {"group": "(none)", "count": 2, "mean": 5.5, "p95": 5.5, "max": 5.5}


def test_stage2_p95_is_nearest_rank():
    records = [{"k": "x", "ms": value} for value in range(40, 0, -1)]
    row = summarize(records, "k", "ms")[0]
    assert (row["mean"], row["p95"], row["max"]) == (20.5, 38, 40)


def test_stage2_a_group_without_numbers():
    row = summarize([{"k": "x"}], "k", "ms")[0]
    assert (row["mean"], row["p95"], row["max"]) == (None, None, None)
    assert summarize([], "k") == []


def test_stage2_timeline_shows_the_silence():
    stamps = ["10:00:01", "10:00:59", "10:03:00"]
    records = [{"ts": f"2026-12-01T{stamp}Z"} for stamp in reversed(stamps)]
    start = 1796119200
    assert timeline(iter(records), 60) == [
        (start, 2),
        (start + 60, 0),
        (start + 120, 0),
        (start + 180, 1),
    ]


def test_stage2_timeline_understands_offsets_and_skips_the_rest():
    records = [
        {"ts": "2026-12-01T07:00:00-03:00"},
        {"ts": "2026-12-01T10:00:09"},
        {"ts": "yesterday"},
        {"ts": 5},
        {"msg": "no time"},
    ]
    assert timeline(records, 10) == [(1796119200, 2)]
    assert timeline([], 10) == []
