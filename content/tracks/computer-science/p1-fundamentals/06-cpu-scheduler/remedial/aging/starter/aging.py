"""A CPU with priorities, where waiting makes a job more important."""

from typing import NamedTuple


class Job(NamedTuple):
    name: str
    arrival: int
    burst: int
    priority: int


def run(jobs: list[Job], aging: int) -> list[str | None]:
    raise NotImplementedError("todo run")


def longest_wait(jobs: list[Job], aging: int) -> dict[str, int]:
    raise NotImplementedError("todo longest_wait")


def starving(jobs: list[Job], aging: int, limit: int) -> list[str]:
    raise NotImplementedError("todo starving")
