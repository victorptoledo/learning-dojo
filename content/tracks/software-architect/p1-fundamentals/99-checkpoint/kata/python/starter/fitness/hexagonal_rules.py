"""The dependency rule of a hexagon, as code over the graph that `import_graph.scan` returns."""

from collections.abc import Mapping


def violations(graph: Mapping[str, set[str]], root: str) -> list[str]:
    """Every forbidden use under `root`, as sorted "from -> to" lines."""
    raise NotImplementedError("todo write the three rules")
