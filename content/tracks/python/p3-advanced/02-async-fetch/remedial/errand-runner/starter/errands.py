"""Three ways to run async functions at the same time."""

from collections.abc import Awaitable, Callable, Sequence
from typing import Any

type Errand = Callable[[], Awaitable[Any]]


async def run_limited(errands: Sequence[Errand], limit: int) -> list[Any]:
    """Run them all, at most `limit` at once; results in input order."""
    raise NotImplementedError("todo: write run_limited()")


async def run_or_default(errand: Errand, seconds: float, default: Any) -> Any:
    """The errand's result, or `default` when it takes too long."""
    raise NotImplementedError("todo: write run_or_default()")


async def run_together(errands: Sequence[Errand]) -> list[Any]:
    """Run them all; one failure cancels the rest and raises an ExceptionGroup."""
    raise NotImplementedError("todo: write run_together()")
