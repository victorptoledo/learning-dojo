"""Napkin math with the latency numbers every programmer should know. See README.md."""

# One round number per row of the lesson's table, in nanoseconds.
LATENCY_NS: dict[str, float] = {
    "cpu_cycle": 0.3,
    "l1": 1,
    "l2": 4,
    "l3": 15,
    "ram": 100,
    "ssd_read_4k": 100_000,
    "dc_round_trip": 500_000,
    "disk_seek": 10_000_000,
    "transatlantic_round_trip": 150_000_000,
}

UNITS = [("ns", 1), ("µs", 1e3), ("ms", 1e6)]


def cost_ns(plan: list[tuple[str, int]]) -> float:
    """The total cost of a plan of (operation, count) pairs, in nanoseconds."""
    total = 0.0
    for operation, count in plan:
        if operation not in LATENCY_NS:
            raise ValueError(f"unknown operation: {operation}")
        if count < 0:
            raise ValueError(f"negative count for {operation}: {count}")
        total += count * LATENCY_NS[operation]
    return total


def human(ns: float) -> str:
    """A duration with three significant digits in ns, µs, ms or s."""
    if ns < 0:
        raise ValueError("a duration cannot be negative")
    rounded = float(f"{ns:.3g}")
    for unit, size in UNITS:
        value = rounded / size
        if value < 1000:
            return f"{float(f'{value:.3g}'):g} {unit}"
    seconds = float(f"{rounded / 1e9:.3g}")
    return f"{seconds:g} s" if seconds < 1000 else f"{seconds:.0f} s"


def bottleneck(plan: list[tuple[str, int]]) -> tuple[str, float]:
    """The operation that costs the most, and its share of the total."""
    totals: dict[str, float] = {}
    for operation, count in plan:
        totals[operation] = totals.get(operation, 0) + cost_ns([(operation, count)])
    total = sum(totals.values())
    if total == 0:
        raise ValueError("the plan costs nothing")
    worst = max(totals, key=lambda operation: totals[operation])
    return worst, totals[worst] / total
