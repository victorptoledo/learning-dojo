from datetime import timedelta

from fake_clock import FakeClock
from load_shedding_queue import LoadSheddingQueue
from queue_types import Priority


def test_critical_jobs_are_served_before_sheddable_ones():
    queue = LoadSheddingQueue(10, 8, timedelta(seconds=5), FakeClock())
    queue.offer("prefetch", Priority.SHEDDABLE)
    queue.offer("checkout", Priority.CRITICAL)
    assert queue.poll() == "checkout"
    assert queue.poll() == "prefetch"
