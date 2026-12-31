import asyncio

import pytest
from errands import run_limited, run_or_default, run_together


class Watcher:
    """Makes errands and records how many run at once and which are cancelled."""

    def __init__(self):
        self.running = 0
        self.most = 0
        self.cancelled = []

    def errand(self, result, seconds=0.01):
        async def run():
            self.running += 1
            self.most = max(self.most, self.running)
            try:
                await asyncio.sleep(seconds)
            except asyncio.CancelledError:
                self.cancelled.append(result)
                raise
            finally:
                self.running -= 1
            if isinstance(result, Exception):
                raise result
            return result

        return run


def test_limited_results_keep_the_input_order():
    watcher = Watcher()
    errands = [watcher.errand("slow", 0.05), watcher.errand("fast", 0.001)]
    assert asyncio.run(run_limited(errands, 2)) == ["slow", "fast"]


def test_limited_never_runs_more_than_the_limit_and_uses_all_of_it():
    watcher = Watcher()
    asyncio.run(run_limited([watcher.errand(n) for n in range(9)], 3))
    assert watcher.most == 3


def test_limited_without_errands():
    assert asyncio.run(run_limited([], 1)) == []


def test_a_bad_limit():
    with pytest.raises(ValueError):
        asyncio.run(run_limited([], 0))


def test_the_result_when_it_is_in_time():
    assert asyncio.run(run_or_default(Watcher().errand("done"), 5, "late")) == "done"


def test_the_default_when_it_is_late():
    watcher = Watcher()
    assert asyncio.run(run_or_default(watcher.errand("done", 30), 0.02, "late")) == "late"
    assert watcher.cancelled == ["done"]


def test_a_failure_is_not_a_timeout():
    with pytest.raises(KeyError):
        asyncio.run(run_or_default(Watcher().errand(KeyError("x")), 5, "late"))


def test_together_runs_at_the_same_time_and_keeps_the_order():
    watcher = Watcher()
    errands = [watcher.errand(n, 0.05 - n / 100) for n in range(4)]
    assert asyncio.run(run_together(errands)) == [0, 1, 2, 3]
    assert watcher.most == 4


def test_together_cancels_the_rest_when_one_fails():
    watcher = Watcher()
    errands = [watcher.errand("long", 30), watcher.errand(ValueError("no"))]
    with pytest.raises(ExceptionGroup) as caught:
        asyncio.run(run_together(errands))
    assert [type(error) for error in caught.value.exceptions] == [ValueError]
    assert watcher.cancelled == ["long"]
