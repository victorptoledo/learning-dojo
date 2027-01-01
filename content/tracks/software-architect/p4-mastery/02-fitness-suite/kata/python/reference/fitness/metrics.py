"""Robert C. Martin's package metrics."""

from fitness.import_graph import package_of
from fitness.package_metrics import PackageMetrics


def measure(graph: dict[str, set[str]], abstract: set[str]) -> dict[str, PackageMetrics]:
    """The metrics of every package that holds a scanned module, sorted by package."""
    packages = sorted({package_of(module) for module in graph})
    return {package: _measure(package, graph, abstract) for package in packages}


def _measure(package: str, graph: dict[str, set[str]], abstract: set[str]) -> PackageMetrics:
    inside = {module for module in graph if package_of(module) == package}
    outside = graph.keys() - inside
    afferent = sum(1 for module in outside if graph[module] & inside)
    efferent = len({used for module in inside for used in graph[module]} & outside)
    coupling = afferent + efferent
    instability = efferent / coupling if coupling else 0.0
    abstractness = len(inside & abstract) / len(inside)
    distance = abs(abstractness + instability - 1)
    return PackageMetrics(package, afferent, efferent, instability, abstractness, distance)
