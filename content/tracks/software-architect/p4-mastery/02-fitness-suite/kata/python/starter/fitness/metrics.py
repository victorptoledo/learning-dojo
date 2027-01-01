"""Robert C. Martin's package metrics."""

from fitness.package_metrics import PackageMetrics


def measure(graph: dict[str, set[str]], abstract: set[str]) -> dict[str, PackageMetrics]:
    """The metrics of every package that holds a scanned module, sorted by package."""
    raise NotImplementedError("todo measure every package")
