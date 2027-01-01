"""Architectural rules written as code, over the graph that `import_graph.scan` returns."""

from collections.abc import Iterable, Mapping


def violations(
    graph: Mapping[str, set[str]], from_package: str, forbidden_packages: Iterable[str]
) -> list[str]:
    """The imports that break "`from_package` uses nothing in the `forbidden_packages`".

    One "from -> to" line each, sorted and without duplicates.
    """
    raise NotImplementedError("todo list the forbidden imports")
