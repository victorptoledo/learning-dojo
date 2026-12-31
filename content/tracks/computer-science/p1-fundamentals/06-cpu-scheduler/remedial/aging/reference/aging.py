"""A CPU with priorities, where waiting makes a job more important."""

from typing import NamedTuple


class Job(NamedTuple):
    name: str
    arrival: int
    burst: int
    priority: int


def _simulate(jobs: list[Job], aging: int) -> tuple[list[str | None], dict[str, int]]:
    left = {job: job.burst for job in jobs}
    waited = dict.fromkeys(jobs, 0)
    longest = {job.name: 0 for job in jobs}
    ticks: list[str | None] = []

    def rank(job: Job) -> tuple[int, int, str]:
        bonus = waited[job] // aging if aging else 0
        return -(job.priority + bonus), job.arrival, job.name

    while left:
        ready = [job for job in left if job.arrival <= len(ticks)]
        chosen = min(ready, key=rank, default=None)
        ticks.append(chosen.name if chosen else None)
        for job in ready:
            waited[job] = 0 if job is chosen else waited[job] + 1
            longest[job.name] = max(longest[job.name], waited[job])
        if chosen:
            left[chosen] -= 1
            if not left[chosen]:
                del left[chosen]
    return ticks, longest


def run(jobs: list[Job], aging: int) -> list[str | None]:
    return _simulate(jobs, aging)[0]


def longest_wait(jobs: list[Job], aging: int) -> dict[str, int]:
    return _simulate(jobs, aging)[1]


def starving(jobs: list[Job], aging: int, limit: int) -> list[str]:
    return sorted(name for name, ticks in longest_wait(jobs, aging).items() if ticks > limit)
