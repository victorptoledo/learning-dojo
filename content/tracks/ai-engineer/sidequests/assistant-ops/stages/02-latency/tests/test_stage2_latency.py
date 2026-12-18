"""Stage 2 contract: independent work in parallel, inside a latency budget."""

import asyncio
import time

import pytest

from assistant import BudgetExceeded, FirstTokenTimeout, gather_context, limited, stream_answer


def after(seconds, value):
    async def step(*args):
        await asyncio.sleep(seconds)
        return value

    return step


async def rerank_reverse(question, passages):
    await asyncio.sleep(0.05)
    return list(reversed(passages))


def run(coro):
    return asyncio.run(coro)


def test_retrieval_and_classification_run_at_the_same_time():
    start = time.perf_counter()
    ctx = run(gather_context("q", after(0.3, ["a", "b"]), after(0.3, "billing"), rerank_reverse, budget=1.0))
    elapsed = time.perf_counter() - start
    assert ctx.passages == ["b", "a"]
    assert ctx.category == "billing"
    assert ctx.notes == []
    assert elapsed < 0.55, f"took {elapsed:.2f}s; one after the other takes 0.65s"


def test_a_slow_classifier_is_dropped_not_waited_for():
    ctx = run(gather_context("q", after(0.1, ["a"]), after(5, "billing"), rerank_reverse, budget=0.5))
    assert ctx.category == "unknown"
    assert "classify skipped" in ctx.notes


def test_a_failing_classifier_is_dropped_too():
    async def broken(q):
        raise RuntimeError("503")

    ctx = run(gather_context("q", after(0.05, ["a"]), broken, rerank_reverse, budget=0.5))
    assert ctx.category == "unknown"


def test_no_time_left_means_no_rerank():
    ctx = run(gather_context("q", after(0.45, ["a", "b"]), after(0.01, "x"), rerank_reverse, budget=0.5))
    assert ctx.passages == ["a", "b"]
    assert ctx.notes == ["rerank skipped"]


def test_a_rerank_that_runs_over_is_abandoned():
    ctx = run(gather_context("q", after(0.05, ["a", "b"]), after(0.01, "x"), after(2, ["z"]), budget=0.4))
    assert ctx.passages == ["a", "b"]
    assert ctx.notes == ["rerank timed out"]


def test_without_retrieval_there_is_no_answer():
    start = time.perf_counter()
    with pytest.raises(BudgetExceeded):
        run(gather_context("q", after(5, ["a"]), after(0.01, "x"), rerank_reverse, budget=0.3))
    assert time.perf_counter() - start < 1


async def chunks(delays, parts):
    for delay, part in zip(delays, parts):
        await asyncio.sleep(delay)
        yield part


def test_streaming_measures_time_to_first_token():
    result = run(stream_answer(chunks([0.2, 0.05, 0.05], ["Hel", "lo", "!"]), 1, 2))
    assert result.text == "Hello!"
    assert result.complete
    assert 0.15 <= result.ttft < 0.3


def test_a_stream_that_runs_over_returns_what_it_has():
    result = run(stream_answer(chunks([0.05, 0.05, 5], ["a", "b", "c"]), 1, 0.5))
    assert (result.text, result.complete) == ("ab", False)


def test_no_first_token_in_time_is_an_error():
    with pytest.raises(FirstTokenTimeout):
        run(stream_answer(chunks([2], ["late"]), 0.2, 5))


def test_an_empty_stream_is_complete():
    result = run(stream_answer(chunks([], []), 1, 1))
    assert (result.text, result.complete) == ("", True)


def test_concurrency_is_limited_and_order_kept():
    in_flight, peak = 0, 0

    def call(i):
        async def go():
            nonlocal in_flight, peak
            in_flight += 1
            peak = max(peak, in_flight)
            await asyncio.sleep(0.05)
            in_flight -= 1
            if i == 3:
                raise ValueError("bad input")
            return i * 10

        return go

    results = run(limited([call(i) for i in range(8)], 3))
    assert peak == 3
    assert results[:3] == [0, 10, 20]
    assert isinstance(results[3], ValueError)
    assert results[7] == 70
    with pytest.raises(ValueError):
        run(limited([], 0))
