"""The boundary rule of a modular monolith, over the graph that `import_graph.scan` returns."""

from collections.abc import Iterable, Mapping


def violations(graph: Mapping[str, set[str]], root: str, modules: Iterable[str]) -> list[str]:
    """Every use that crosses a module boundary other than through an api, sorted."""
    homes = [f"{root}.{name}" for name in modules]

    def home_of(name: str) -> str | None:
        return next((home for home in homes if _is_in(name, home)), None)

    def is_forbidden(module: str, used: str) -> bool:
        ours, theirs = home_of(module), home_of(used)
        if ours is None or theirs is None:
            return False
        if ours != theirs:
            return not _is_in(used, f"{theirs}.api")
        return _is_in(module, f"{ours}.api") and _is_in(used, f"{ours}.internal")

    return sorted(
        f"{module} -> {used}"
        for module, uses in graph.items()
        for used in uses
        if is_forbidden(module, used)
    )


def _is_in(module: str, package: str) -> bool:
    return module == package or module.startswith(package + ".")
