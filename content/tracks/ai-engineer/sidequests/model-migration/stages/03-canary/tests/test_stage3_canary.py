"""Stage 3 contract: a canary that grows by steps, sticky per user, and rolls back on bad metrics."""

from migration import Canary, bucket, p95


def test_buckets_are_stable_and_spread():
    assert [bucket(u) for u in ["ana", "bob", "carla", "user-1", "user-2"]] == [
        79,
        12,
        38,
        52,
        7,
    ]
    counts = [0] * 10
    for i in range(5000):
        counts[bucket(f"user-{i}") // 10] += 1
    assert all(400 <= c <= 600 for c in counts)


def test_p95():
    assert p95([]) is None
    assert p95(list(range(1, 21))) == 19
    assert p95([300]) == 300


def test_routing_follows_the_percentage_and_the_user():
    canary = Canary(steps=(10, 50, 100))
    assert canary.percent == 10
    assert canary.route("user-2") == "candidate"
    assert canary.route("bob") == "primary"
    share = sum(canary.route(f"user-{i}") == "candidate" for i in range(5000)) / 5000
    assert 0.08 <= share <= 0.12


def feed(canary, arm, n, ok=True, ms=100):
    for _ in range(n):
        canary.record(arm, ok, ms)


def test_it_waits_for_enough_requests_then_advances_and_resets():
    canary = Canary(steps=(1, 5, 100), min_requests=50)
    assert canary.evaluate() == "wait"
    feed(canary, "primary", 200)
    feed(canary, "candidate", 49)
    assert canary.evaluate() == "wait"
    feed(canary, "candidate", 1)
    assert canary.evaluate() == "advance"
    assert canary.percent == 5
    assert canary.metrics == {"primary": [], "candidate": []}


def test_it_finishes_at_100():
    canary = Canary(steps=(50, 100), min_requests=10)
    feed(canary, "candidate", 10)
    assert canary.evaluate() == "advance"
    feed(canary, "candidate", 10)
    assert canary.evaluate() == "done"
    assert canary.state == "done"
    assert canary.history == [("advance", 100), ("done", 100)]
    assert canary.evaluate() == "done"


def test_errors_roll_back_at_once():
    canary = Canary(steps=(5, 100), min_requests=100, max_error_rate=0.02)
    feed(canary, "candidate", 30)
    feed(canary, "candidate", 1, ok=False)
    assert canary.evaluate() == "rollback"
    assert canary.percent == 0
    assert canary.route("user-2") == "primary"
    assert canary.history == [("rollback", 5)]


def test_a_slow_candidate_rolls_back():
    canary = Canary(steps=(5, 100), min_requests=10, max_latency_ratio=1.2)
    feed(canary, "primary", 20, ms=200)
    feed(canary, "candidate", 20, ms=230)
    assert canary.evaluate() == "advance"
    feed(canary, "primary", 20, ms=200)
    feed(canary, "candidate", 20, ms=250)
    assert canary.evaluate() == "rollback"


def test_failed_requests_do_not_count_for_latency():
    canary = Canary(steps=(5, 100), min_requests=10, max_error_rate=0.5)
    feed(canary, "primary", 20, ms=200)
    feed(canary, "candidate", 18, ms=200)
    feed(canary, "candidate", 2, ok=False, ms=5000)
    assert canary.evaluate() == "advance"
