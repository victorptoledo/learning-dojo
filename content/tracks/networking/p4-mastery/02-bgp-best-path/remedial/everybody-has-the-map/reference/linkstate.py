import heapq
from dataclasses import dataclass

Map = dict[str, dict[str, int]]
HIGHEST = 65535


@dataclass(frozen=True)
class Way:
    cost: int
    via: tuple[str, ...]


def links(says: Map) -> Map:
    return {
        router: {other: cost for other, cost in neighbours.items() if router in says.get(other, {})}
        for router, neighbours in says.items()
    }


def table(says: Map, me: str) -> dict[str, Way]:
    good = links(says)
    if me not in good:
        raise KeyError(me)
    costs = {me: 0}
    first_steps: dict[str, set[str]] = {me: set()}
    finished: set[str] = set()
    queue = [(0, me)]
    while queue:
        cost, router = heapq.heappop(queue)
        if router in finished:
            continue
        # All costs are positive, so nothing can add a first step to a finished router.
        finished.add(router)
        for other, price in good[router].items():
            steps = {other} if router == me else first_steps[router]
            total = cost + price
            if other not in costs or total < costs[other]:
                costs[other] = total
                first_steps[other] = set(steps)
                heapq.heappush(queue, (total, other))
            elif total == costs[other]:
                first_steps[other] |= steps
    return {router: Way(costs[router], tuple(sorted(first_steps[router]))) for router in costs if router != me}


def overloaded(says: Map, router: str) -> Map:
    result = {name: dict(neighbours) for name, neighbours in says.items()}
    result[router] = dict.fromkeys(says[router], HIGHEST)
    return result


def changes(before: Map, after: Map, me: str) -> list[str]:
    old, new = table(before, me), table(after, me)
    result = []
    for router in sorted(old.keys() | new.keys()):
        if router not in new:
            result.append(f"{router}: gone")
        elif router not in old:
            result.append(f"{router}: new, via {', '.join(new[router].via)}")
        elif old[router].via != new[router].via:
            result.append(f"{router}: via {', '.join(old[router].via)} → via {', '.join(new[router].via)}")
    return result
