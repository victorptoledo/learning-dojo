import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from fake_clock import FakeClock
from load_shedding_queue import LoadSheddingQueue
from queue_types import Priority, QueueStats

CRITICAL, SHEDDABLE = Priority.CRITICAL, Priority.SHEDDABLE


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


def queue_of(capacity: int, limit: int, clock: FakeClock, seconds: float = 5) -> LoadSheddingQueue:
    return LoadSheddingQueue(capacity, limit, timedelta(seconds=seconds), clock)


def drain(queue: LoadSheddingQueue) -> list[str]:
    return list(iter(queue.poll, None))


def test_each_priority_is_first_in_first_out_and_critical_goes_first(clock):
    queue = queue_of(10, 10, clock)
    for job, priority in [("s1", SHEDDABLE), ("c1", CRITICAL), ("s2", SHEDDABLE), ("c2", CRITICAL)]:
        queue.offer(job, priority)
    assert drain(queue) == ["c1", "c2", "s1", "s2"]
    assert queue.poll() is None


def test_sheddable_work_is_refused_past_its_limit_but_critical_work_is_not(clock):
    queue = queue_of(4, 2, clock)
    assert queue.offer("s1", SHEDDABLE)
    assert queue.offer("s2", SHEDDABLE)
    assert not queue.offer("s3", SHEDDABLE)
    assert queue.offer("c1", CRITICAL)
    assert queue.offer("c2", CRITICAL)
    assert queue.size() == 4
    assert not queue.offer("s4", SHEDDABLE), "the limit counts jobs of any priority"
    assert queue.stats() == QueueStats(4, 2, 0, 0, 0)


def test_a_critical_job_pushes_out_the_newest_sheddable_job(clock):
    queue = queue_of(3, 3, clock)
    for job in ("s1", "s2", "s3"):
        queue.offer(job, SHEDDABLE)
    assert queue.offer("c1", CRITICAL)
    assert queue.stats().shed == 1
    assert drain(queue) == ["c1", "s1", "s2"]


def test_a_queue_full_of_critical_work_rejects_more(clock):
    queue = queue_of(2, 1, clock)
    assert [queue.offer(job, CRITICAL) for job in ("c1", "c2", "c3")] == [True, True, False]
    assert queue.stats() == QueueStats(2, 1, 0, 0, 0)


def test_jobs_that_waited_too_long_are_dropped_not_served(clock):
    queue = queue_of(10, 10, clock, seconds=2)
    queue.offer("old", CRITICAL)
    clock.advance(seconds=1.5)
    queue.offer("fresh", CRITICAL)
    queue.offer("fresh-s", SHEDDABLE)
    clock.advance(seconds=0.5)
    assert queue.poll() == "fresh", "old waited exactly 2 s and is expired"
    assert queue.poll() == "fresh-s"
    assert queue.stats() == QueueStats(3, 0, 0, 1, 2)


def test_expired_jobs_free_room_for_new_work(clock):
    queue = queue_of(2, 2, clock, seconds=1)
    queue.offer("a", CRITICAL)
    queue.offer("b", SHEDDABLE)
    assert not queue.offer("c", SHEDDABLE)
    clock.advance(seconds=1)
    assert queue.offer("c", SHEDDABLE)
    assert queue.size() == 1
    assert queue.stats().expired == 2


def test_a_zero_sheddable_limit_refuses_all_sheddable_work(clock):
    queue = queue_of(5, 0, clock)
    assert not queue.offer("s", SHEDDABLE)
    assert queue.offer("c", CRITICAL)


def test_concurrent_offers_never_overfill_the_queue(clock):
    queue = queue_of(100, 50, clock)
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)  # makes the threads interleave often
    try:
        with ThreadPoolExecutor(8) as pool:
            accepted = sum(pool.map(lambda i: queue.offer(f"job-{i}", CRITICAL), range(1000)))
    finally:
        sys.setswitchinterval(interval)
    assert accepted == 100
    assert queue.stats() == QueueStats(100, 900, 0, 0, 0)


def test_impossible_queues_are_refused(clock):
    for capacity, limit, seconds in [(0, 0, 1), (5, 6, 1), (5, -1, 1), (5, 2, 0)]:
        with pytest.raises(ValueError):
            queue_of(capacity, limit, clock, seconds)
