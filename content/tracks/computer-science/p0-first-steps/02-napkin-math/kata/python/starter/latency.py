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


def cost_ns(plan: list[tuple[str, int]]) -> float:
    """The total cost of a plan of (operation, count) pairs, in nanoseconds."""
    raise NotImplementedError("add up count * latency for each step")


def human(ns: float) -> str:
    """A duration with three significant digits in ns, µs, ms or s."""
    raise NotImplementedError("round, then pick the unit")


def bottleneck(plan: list[tuple[str, int]]) -> tuple[str, float]:
    """The operation that costs the most, and its share of the total."""
    raise NotImplementedError("find the dominant step")
