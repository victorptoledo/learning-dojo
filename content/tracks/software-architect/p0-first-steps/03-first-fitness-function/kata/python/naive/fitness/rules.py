"""Architectural rules written as code, over the graph that `import_graph.scan` returns."""

from collections.abc import Iterable, Mapping


def violations(
    graph: Mapping[str, set[str]], from_package: str, forbidden_packages: Iterable[str]
) -> list[str]:
    """The imports that break "`from_package` uses nothing in the `forbidden_packages`".

    One "from -> to" line each, sorted and without duplicates.
    """
    forbidden = list(forbidden_packages)
    return sorted(
        f"{module} -> {used}"
        for module, uses in graph.items()
        if _is_in(module, from_package)
        for used in uses
        if any(_is_in(used, package) for package in forbidden)
    )


def _is_in(module: str, package: str) -> bool:
    return module == package or module.startswith(package + ".")
