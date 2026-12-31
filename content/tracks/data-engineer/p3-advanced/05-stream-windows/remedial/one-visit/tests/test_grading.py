import random

from sessions import Session, Sessions


def visits(times, gap):
    """The right answer, when all clicks are known."""
    result = []
    for time in sorted(times):
        if result and time - result[-1][1] < gap:
            result[-1] = (result[-1][0], time, result[-1][2] + 1)
        else:
            result.append((time, time, 1))
    return result


def test_the_exact_gap():
    sessions = Sessions(gap=10, lateness=100)
    assert sessions.add("a", 50) == "new"
    assert sessions.add("a", 60) == "new"
    assert sessions.add("a", 69) == "extended"
    assert sessions.add("a", 40) == "new"
    assert sessions.add("a", 31) == "extended"
    assert sessions.open_sessions("a") == [Session("a", 31, 40, 2), Session("a", 50, 50, 1), Session("a", 60, 69, 2)]


def test_a_late_click_joins_two_visits():
    sessions = Sessions(gap=10, lateness=100)
    for time in (50, 60, 65):
        sessions.add("a", time)
    assert sessions.add("a", 55) == "joined"
    assert sessions.open_sessions("a") == [Session("a", 50, 65, 4)]
    assert sessions.add("a", 57) == "extended"
    assert sessions.add("a", 57) == "extended"
    assert sessions.open_sessions("a") == [Session("a", 50, 65, 6)]


def test_keys_have_their_own_visits_and_one_watermark():
    sessions = Sessions(gap=10, lateness=5)
    assert sessions.add("a", 100) == "new"
    assert sessions.add("b", 102) == "new"
    assert sessions.add("b", 97) == "extended"
    assert sessions.add("c", 96) == "late"
    assert sessions.open_sessions("c") == []
    assert sessions.add("c", 200) == "new"
    assert sessions.add("a", 194) == "late"
    assert sessions.closed() == [Session("a", 100, 100, 1), Session("b", 97, 102, 2)]


def test_when_a_visit_is_finished():
    sessions = Sessions(gap=10, lateness=5)
    sessions.add("a", 100)
    sessions.add("x", 114)
    assert sessions.closed() == []
    sessions.add("x", 115)
    assert sessions.closed() == [Session("a", 100, 100, 1)]
    assert sessions.closed() == []
    assert sessions.open_sessions("a") == []
    assert sessions.add("a", 110) == "new"


def test_order_of_the_finished_ones():
    sessions = Sessions(gap=5, lateness=0)
    for key, time in [("b", 1), ("a", 1), ("c", 1), ("c", 3), ("a", 20), ("z", 1000)]:
        sessions.add(key, time)
    assert [(s.key, s.end) for s in sessions.closed()] == [("a", 1), ("b", 1), ("c", 3), ("a", 20)]


def test_the_same_result_in_any_order():
    rng = random.Random(5)
    for _ in range(100):
        times = [rng.randrange(300) for _ in range(30)]
        sessions = Sessions(gap=12, lateness=1000)
        for time in times:
            assert sessions.add("a", time) != "late"
        assert [(s.start, s.end, s.clicks) for s in sessions.open_sessions("a")] == visits(times, 12)


def test_nothing_is_lost_and_nothing_comes_twice():
    rng = random.Random(6)
    times = [i * 3 + rng.randrange(20) for i in range(500)]
    sessions, found, late = Sessions(gap=4, lateness=20), [], 0
    for i, time in enumerate(times):
        late += sessions.add("a", time) == "late"
        if i % 7 == 0:
            found += sessions.closed()
    sessions.add("z", 10_000)
    found += sessions.closed()
    assert late == 0
    assert [(s.start, s.end, s.clicks) for s in found] == visits(times, 4)
