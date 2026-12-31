"""Finds deadlocks: those of this moment, and those that could happen."""

import heapq
from collections import defaultdict
from itertools import pairwise


def deadlocked(holds: dict[str, str], waits: dict[str, str]) -> list[str]:
    stuck = set(waits)
    while True:
        # Whoever waits for a thread that can go on can go on later, too.
        free = {thread for thread in stuck if holds.get(waits[thread]) not in stuck}
        if not free:
            return sorted(stuck)
        stuck -= free


def risky(programs: list[list[str]]) -> bool:
    try:
        safe_order(programs)
    except ValueError:
        return True
    return False


def safe_order(programs: list[list[str]]) -> list[str]:
    after: dict[str, set[str]] = defaultdict(set)
    before = {lock: 0 for program in programs for lock in program}
    for program in programs:
        for first, second in pairwise(program):
            if second not in after[first]:
                after[first].add(second)
                before[second] += 1
    ready = [lock for lock, count in before.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        lock = heapq.heappop(ready)
        order.append(lock)
        for later in after[lock]:
            before[later] -= 1
            if before[later] == 0:
                heapq.heappush(ready, later)
    if len(order) < len(before):
        raise ValueError("the programs take their locks in a circle")
    return order
