"""Stage 4 contract: secondary sort and sessionization, computed partition by partition."""

import random

from engine import Context, session_metrics, sessionize


def event(user, ts, page):
    return {"user": user, "ts": ts, "page": page}


def test_repartition_and_sort_groups_and_orders():
    ctx = Context()
    rows = [
        event(u, t, "p")
        for u, t in [("b", 5), ("a", 9), ("b", 1), ("a", 2), ("c", 4), ("a", 5)]
    ]
    parts = (
        ctx.parallelize(rows, 3)
        .repartition_and_sort(lambda e: e["user"], lambda e: (e["user"], e["ts"]), 2)
        .glom()
    )
    seen = {}
    for i, part in enumerate(parts):
        assert part == sorted(part, key=lambda e: (e["user"], e["ts"]))
        for e in part:
            assert seen.setdefault(e["user"], i) == i


def test_map_partitions_sees_a_whole_partition():
    ctx = Context()
    ds = ctx.parallelize(range(10), 3).map_partitions(lambda rows: [sum(rows)])
    assert ds.collect() == [3, 12, 30]
    assert ds.explain() == ["parallelize(3)", "map_partitions"]


EVENTS = [
    event("ana", 100, "/home"),
    event("bob", 50, "/pricing"),
    event("ana", 2500, "/home"),
    event("ana", 400, "/docs"),
    event("ana", 4300, "/blog"),
    event("bob", 1850, "/signup"),
    event("ana", 2300, "/docs"),
]


def test_session_boundaries():
    ctx = Context()
    sessions = sorted(
        sessionize(ctx.parallelize(EVENTS, 2), gap=1800).collect(),
        key=lambda s: s["session"],
    )
    assert [(s["session"], s["start"], s["end"], s["events"]) for s in sessions] == [
        ("ana#1", 100, 400, 2),
        ("ana#2", 2300, 4300, 3),
        ("bob#1", 50, 1850, 2),
    ]
    assert sessions[1]["landing"] == "/docs" and sessions[1]["exit"] == "/blog"
    assert sessions[2]["duration"] == 1800
    short = sorted(
        sessionize(ctx.parallelize(EVENTS, 3), gap=1799).collect(),
        key=lambda s: s["session"],
    )
    assert [s["session"] for s in short] == [
        "ana#1",
        "ana#2",
        "ana#3",
        "bob#1",
        "bob#2",
    ]
    assert sessions[0] == {
        "user": "ana",
        "session": "ana#1",
        "start": 100,
        "end": 400,
        "events": 2,
        "landing": "/home",
        "exit": "/docs",
        "duration": 300,
    }


def test_metrics():
    sessions = [
        {"user": "a", "events": 1, "duration": 0},
        {"user": "a", "events": 4, "duration": 300},
        {"user": "b", "events": 2, "duration": 61},
    ]
    assert session_metrics(sessions) == {
        "sessions": 3,
        "users": 2,
        "bounce_rate": 0.33,
        "avg_duration": 120.3,
    }
    assert session_metrics([]) == {
        "sessions": 0,
        "users": 0,
        "bounce_rate": 0.0,
        "avg_duration": 0.0,
    }


def reference_sessions(events, gap):
    out = []
    for user in sorted({e["user"] for e in events}):
        times = sorted(e["ts"] for e in events if e["user"] == user)
        start = prev = times[0]
        count = 1
        for t in times[1:]:
            if t - prev > gap:
                out.append((user, start, prev, count))
                start, count = t, 0
            prev = t
            count += 1
        out.append((user, start, prev, count))
    return sorted(out)


def test_many_users_over_many_partitions():
    rng = random.Random(3)
    events = [
        event(f"u{rng.randrange(30)}", rng.randrange(0, 50_000), "/p")
        for _ in range(2000)
    ]
    ctx = Context()
    got = sessionize(ctx.parallelize(events, 7), gap=900, partitions=5).collect()
    assert sorted(
        (s["user"], s["start"], s["end"], s["events"]) for s in got
    ) == reference_sessions(events, 900)
