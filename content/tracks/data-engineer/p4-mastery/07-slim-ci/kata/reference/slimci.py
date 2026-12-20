"""Slim CI for a dbt-style project: what to build, what to defer, what breaks. See README.md."""

import heapq

Manifest = dict[str, dict]


def modified(prod: Manifest, pr: Manifest) -> list[str]:
    return sorted(
        name for name, model in pr.items()
        if name not in prod or prod[name]["checksum"] != model["checksum"]
    )


def build_order(pr: Manifest, selected: list[str]) -> list[str]:
    children: dict[str, set[str]] = {name: set() for name in pr}
    for name, model in pr.items():
        for parent in model.get("depends_on", []):
            if parent in pr:
                children[parent].add(name)
    chosen: set[str] = set()
    stack = [name for name in selected if name in pr]
    while stack:
        name = stack.pop()
        if name not in chosen:
            chosen.add(name)
            stack.extend(children[name])
    # Kahn's algorithm over the whole graph, so cycles anywhere are found; ties alphabetical.
    indegree = {name: sum(1 for p in pr[name].get("depends_on", []) if p in pr) for name in pr}
    ready = [name for name, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        name = heapq.heappop(ready)
        order.append(name)
        for child in children[name]:
            indegree[child] -= 1
            if indegree[child] == 0:
                heapq.heappush(ready, child)
    if len(order) != len(pr):
        stuck = sorted(name for name in pr if name not in order)
        raise ValueError(f"dependency cycle among {stuck}")
    return [name for name in order if name in chosen]


def breaking(prod: Manifest, pr: Manifest) -> list[str]:
    problems = []
    for name, old in prod.items():
        if not old.get("contract", False):
            continue
        if name not in pr:
            problems.append(f"{name}: model removed")
            continue
        new_columns = pr[name].get("columns", {})
        for column, old_type in old.get("columns", {}).items():
            if column not in new_columns:
                problems.append(f"{name}: column {column} removed")
            elif new_columns[column] != old_type:
                problems.append(f"{name}: column {column} changed from {old_type} to {new_columns[column]}")
    return sorted(problems)


def ci_plan(prod: Manifest, pr: Manifest) -> dict:
    build = build_order(pr, modified(prod, pr))
    built = set(build)
    defer = sorted({
        parent
        for name in build
        for parent in pr[name].get("depends_on", [])
        if parent in pr and parent not in built
    })
    problems = breaking(prod, pr)
    return {"build": build, "defer": defer, "breaking": problems, "ok": not problems}
