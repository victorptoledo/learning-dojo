from aging import Job, longest_wait, run, starving

STREAM = [Job(f"vip{i:02}", i, 1, 5) for i in range(20)]
SMALL = Job("small", 0, 1, 1)


def text(ticks):
    return "".join(name or "." for name in ticks)


def test_priorities_and_ties():
    assert text(run([Job("a", 0, 2, 1), Job("b", 0, 1, 2), Job("c", 0, 1, 1)], 0)) == "baac"
    assert text(run([Job("z", 0, 2, 1), Job("a", 1, 1, 1)], 0)) == "zza"
    assert run([], 3) == []


def test_a_more_important_job_takes_the_cpu():
    assert text(run([Job("a", 0, 3, 1), Job("b", 1, 2, 9)], 0)) == "abbaa"


def test_the_cpu_can_have_nothing_to_do():
    assert text(run([Job("a", 2, 1, 1), Job("b", 5, 1, 1)], 0)) == "..a..b"


def test_without_aging_a_job_starves():
    ticks = run([*STREAM, SMALL], 0)
    assert ticks.index("small") == 20
    assert longest_wait([*STREAM, SMALL], 0)["small"] == 20
    assert starving([*STREAM, SMALL], 0, 10) == ["small"]


def test_with_aging_it_gets_its_turn():
    # Four steps of 3 ticks make it as important as the others, and it came first.
    ticks = run([*STREAM, SMALL], 3)
    assert ticks.index("small") == 12
    assert longest_wait([*STREAM, SMALL], 3)["small"] == 12
    assert starving([*STREAM, SMALL], 3, 12) == []
    assert starving([*STREAM, SMALL], 3, 11) == ["small"]


def test_who_ran_starts_to_wait_again():
    ticks = text(run([Job("a", 0, 14, 3), Job("b", 0, 3, 1)], 2))
    assert ticks == "aaaaaab" + "aaaaaab" + "aab"
    assert longest_wait([Job("a", 0, 9, 3), Job("b", 0, 3, 1)], 0) == {"a": 0, "b": 9}


def test_only_ticks_after_the_arrival_count():
    assert longest_wait([Job("a", 0, 5, 1), Job("b", 3, 1, 1)], 0) == {"a": 0, "b": 2}
    assert longest_wait([Job("a", 4, 1, 1)], 1) == {"a": 0}
