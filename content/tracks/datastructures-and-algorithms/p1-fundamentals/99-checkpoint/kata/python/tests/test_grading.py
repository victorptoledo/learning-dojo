import random

import pytest
from event_window import EventWindow
from time_limit import time_limit


def assert_matches(window, live, now):
    """Compares every answer with a scan of the live events (user, latency)."""
    latencies = [latency for _, latency in live]
    assert window.now() == now
    assert window.count() == len(live), f"count at {now}"
    assert window.distinct_users() == len({user for user, _ in live}), f"distinct users at {now}"
    for user in ("u0", "u1", "u2", "u3", "nobody"):
        assert window.count_for(user) == sum(u == user for u, _ in live), f"{user} at {now}"
    assert window.max_latency() == max(latencies, default=None), f"max latency at {now}"
    if latencies:
        assert window.average_latency() == pytest.approx(sum(latencies) / len(latencies))
    else:
        assert window.average_latency() is None


def test_random_streams_match_a_slow_window():
    rng = random.Random(21)
    for _ in range(40):
        size, now, events = rng.randint(1, 50), 0, []
        window = EventWindow(size)
        for _ in range(200):
            now += rng.randrange(8)
            if rng.randrange(5) == 0:
                window.advance_to(now)
            else:
                user, latency = f"u{rng.randrange(4)}", rng.randrange(6)
                events.append((now, user, latency))
                window.record(now, user, latency)
            assert_matches(window, [(u, ms) for t, u, ms in events if t > now - size], now)


def test_the_boundary_is_exclusive():
    window = EventWindow(10)
    window.record(5, "a", 1)
    window.advance_to(14)
    assert window.count() == 1, "5 > 14 - 10"
    window.advance_to(15)
    assert window.count() == 0, "5 <= 15 - 10"
    assert window.max_latency() is None
    assert window.average_latency() is None
    assert window.distinct_users() == 0


def test_asking_for_an_unknown_user_does_not_add_one():
    window = EventWindow(10)
    window.record(5, "a", 1)
    assert window.count_for("nobody") == 0
    assert window.distinct_users() == 1


def test_equal_latencies_leave_one_at_a_time():
    window = EventWindow(3)
    window.record(1, "a", 7)
    window.record(2, "b", 7)
    window.record(3, "c", 2)
    window.advance_to(4)
    assert window.max_latency() == 7, "the second 7 is still there"
    window.advance_to(5)
    assert window.max_latency() == 2


def test_bad_input_is_refused():
    with pytest.raises(ValueError):
        EventWindow(0)
    window = EventWindow(100)
    window.record(50, "a", 1)
    for bad in [(49, "a", 1), (60, " ", 1), (60, "", 1), (60, "a", -1)]:
        with pytest.raises(ValueError):
            window.record(*bad)
    with pytest.raises(ValueError):
        window.advance_to(10)
    assert window.now() == 50, "a refused event does not move the clock"
    window.record(50, "b", 3)
    assert window.count() == 2, "the same timestamp is fine"


def test_a_long_stream_with_a_large_window_is_fast():
    window = EventWindow(50_000)
    with time_limit(5):
        for t in range(1, 200_001):
            window.record(t, f"user{t % 5_000}", 5_000 if t % 1_000 == 0 else t * 7_919 % 1_000)
            window.count()
            window.distinct_users()
            window.max_latency()
            window.average_latency()
    assert window.count() == 50_000
    assert window.distinct_users() == 5_000
    assert window.max_latency() == 5_000
