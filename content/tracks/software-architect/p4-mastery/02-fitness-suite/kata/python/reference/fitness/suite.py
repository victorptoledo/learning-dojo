"""The suite the build runs."""

from fitness.cycles import find_cycles
from fitness.import_graph import package_dependencies
from fitness.metrics import measure


def violations(graph: dict[str, set[str]], abstract: set[str]) -> list[str]:
    """Every package cycle, and every package far from the main sequence, sorted."""
    cycles = [f"cycle: {', '.join(cycle)}" for cycle in find_cycles(package_dependencies(graph))]
    far = [
        f"main sequence: {metrics.package} D={metrics.distance:.2f}"
        for metrics in measure(graph, abstract).values()
        if metrics.distance > 0.7
    ]
    return sorted(cycles + far)
