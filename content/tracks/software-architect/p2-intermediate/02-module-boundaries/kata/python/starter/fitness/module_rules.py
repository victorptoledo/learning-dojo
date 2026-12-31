"""The boundary rule of a modular monolith, over the graph that `import_graph.scan` returns."""

from collections.abc import Iterable, Mapping


def violations(graph: Mapping[str, set[str]], root: str, modules: Iterable[str]) -> list[str]:
    """Every use that crosses a module boundary other than through an api, sorted."""
    raise NotImplementedError("todo write the module boundary rule")
