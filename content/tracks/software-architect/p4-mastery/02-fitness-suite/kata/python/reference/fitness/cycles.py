def find_cycles(packages: dict[str, set[str]]) -> list[list[str]]:
    """The groups of two or more packages that all reach each other, sorted."""
    reach = {package: _reachable(packages, package) for package in packages}
    groups = {
        tuple(
            sorted(
                {package} | {other for other in reach[package] if package in reach.get(other, ())}
            )
        )
        for package in packages
    }
    return [list(group) for group in sorted(groups) if len(group) > 1]


def _reachable(packages: dict[str, set[str]], start: str) -> set[str]:
    seen: set[str] = set()
    todo = [start]
    while todo:
        for used in packages.get(todo.pop(), set()) - seen:
            seen.add(used)
            todo.append(used)
    return seen
