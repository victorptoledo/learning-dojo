"""Three ways to run async functions at the same time."""

import asyncio
from collections.abc import Awaitable, Callable, Sequence
from typing import Any

type Errand = Callable[[], Awaitable[Any]]


async def run_limited(errands: Sequence[Errand], limit: int) -> list[Any]:
    """Run them all, at most `limit` at once; results in input order."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    slots = asyncio.Semaphore(limit)

    async def run(errand: Errand) -> Any:
        async with slots:
            return await errand()

    return await asyncio.gather(*(run(errand) for errand in errands))


async def run_or_default(errand: Errand, seconds: float, default: Any) -> Any:
    """The errand's result, or `default` when it takes too long."""
    try:
        async with asyncio.timeout(seconds) as deadline:
            return await errand()
    except TimeoutError:
        # A TimeoutError of the errand's own is a failure, not our deadline.
        if deadline.expired():
            return default
        raise


async def run_together(errands: Sequence[Errand]) -> list[Any]:
    """Run them all; one failure cancels the rest and raises an ExceptionGroup."""

    async def run(errand: Errand) -> Any:
        return await errand()

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(run(errand)) for errand in errands]
    return [task.result() for task in tasks]
