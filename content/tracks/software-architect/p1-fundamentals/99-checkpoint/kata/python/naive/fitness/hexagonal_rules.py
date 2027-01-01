"""The dependency rule of a hexagon, as code over the graph that `import_graph.scan` returns."""

from collections.abc import Mapping

from fitness.import_graph import AMBIENT, package_of


def violations(graph: Mapping[str, set[str]], root: str) -> list[str]:
    """Every forbidden use under `root`, as sorted "from -> to" lines."""
    return sorted(
        f"{module} -> {used}"
        for module, uses in graph.items()
        for used in uses
        if _is_forbidden(module, used, root)
    )


def _is_forbidden(module: str, used: str, root: str) -> bool:
    in_domain = _is_in(module, f"{root}.domain")
    if not in_domain and not _is_in(module, f"{root}.application"):
        return False
    outer_ring = (
        _is_in(used, f"{root}.adapters") or package_of(used) == root and not _is_layer(used, root)
    )
    return used == AMBIENT or outer_ring or in_domain and _is_in(used, f"{root}.application")


def _is_layer(name: str, root: str) -> bool:
    """`root.domain` itself has the package `root`, but it is a ring, not the composition root."""
    return name in {f"{root}.domain", f"{root}.application"}


def _is_in(module: str, package: str) -> bool:
    return module == package or module.startswith(package + ".")
