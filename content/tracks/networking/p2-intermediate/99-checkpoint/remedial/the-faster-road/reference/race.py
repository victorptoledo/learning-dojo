import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from itertools import chain, zip_longest
from typing import Any


class AllFailed(OSError):
    def __init__(self, failed: dict[str, str]) -> None:
        super().__init__("; ".join(f"{address}: {error}" for address, error in failed.items()) or "no address")
        self.failed = failed


@dataclass
class Won:
    address: str
    connection: Any
    failed: dict[str, str] = field(default_factory=dict)


def order(addresses: list[str]) -> list[str]:
    different = list(dict.fromkeys(addresses))
    if not different:
        return []
    first_is_six = ":" in different[0]
    first = [address for address in different if (":" in address) == first_is_six]
    second = [address for address in different if (":" in address) != first_is_six]
    return [address for address in chain.from_iterable(zip_longest(first, second)) if address]


async def connect(
    addresses: list[str], open: Callable[[str], Awaitable[Any]], delay: float = 0.25, limit: float = 10.0
) -> Won:
    attempts: dict[str, asyncio.Future[Any]] = {}
    winner: str | None = None
    try:
        async with asyncio.timeout(limit):
            waiting = order(addresses)
            running: set[asyncio.Future[Any]] = set()
            while winner is None and (waiting or running):
                if waiting:
                    address = waiting.pop(0)
                    last = attempts[address] = asyncio.ensure_future(open(address))
                    running.add(last)
                winner = await _wait(attempts, running, last, delay if waiting else None)
        failed = {a: str(t.exception()) for a, t in attempts.items() if t.done() and t.exception()}
        if winner is None:
            raise AllFailed(failed)
        return Won(winner, attempts[winner].result(), failed)
    finally:
        await _clean_up([task for address, task in attempts.items() if address != winner])


async def _wait(
    attempts: dict[str, asyncio.Future[Any]], running: set[asyncio.Future[Any]], last: asyncio.Future[Any], delay: float | None
) -> str | None:
    """Until somebody wins, or it is time for the next attempt, or all have failed."""
    loop = asyncio.get_running_loop()
    end = None if delay is None else loop.time() + delay
    while running:
        left = None if end is None else max(0.0, end - loop.time())
        done, _ = await asyncio.wait(running, timeout=left, return_when=asyncio.FIRST_COMPLETED)
        running -= done
        for address, task in attempts.items():
            if task in done and task.exception() is None:
                return address
        if end is not None and (not done or last in done):
            return None
    return None


async def _clean_up(tasks: list[asyncio.Future[Any]]) -> None:
    for task in tasks:
        task.cancel()
    for result in await asyncio.gather(*tasks, return_exceptions=True):
        if not isinstance(result, BaseException):
            result.close()
