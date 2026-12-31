from dataclasses import dataclass, field
from typing import Any

Data = dict[str, list[dict[str, Any]]]
Place = tuple[str, Any]


@dataclass(frozen=True)
class Table:
    name: str
    key: str
    on_forget: str
    links: dict[str, str] = field(default_factory=dict)
    personal: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Step:
    action: str
    table: str
    key: Any


def _links_to(tables: list[Table], data: Data) -> dict[Place, list[Place]]:
    """For each row, the rows that link to it."""
    result: dict[Place, list[Place]] = {(t.name, row[t.key]): [] for t in tables for row in data.get(t.name, [])}
    for table in tables:
        for row in data.get(table.name, []):
            for column, target in table.links.items():
                if (target, row[column]) in result:
                    result[target, row[column]].append((table.name, row[table.key]))
    return result


def plan(tables: list[Table], data: Data, table: str, key: Any) -> list[Step]:
    links_to = _links_to(tables, data)
    by_name = {t.name: t for t in tables}
    found = {(table, key): None}
    todo = [(table, key)]
    while todo:
        for place in links_to[todo.pop()]:
            if place not in found:
                found[place] = None
                todo.append(place)

    # A row can go only when all rows that link to it are gone.
    deleted: list[Place] = []
    waiting = sorted(place for place in found if by_name[place[0]].on_forget == "delete")
    while ready := next((place for place in waiting if all(other in deleted for other in links_to[place])), None):
        waiting.remove(ready)
        deleted.append(ready)

    rest = [Step(_action(by_name[place[0]]), *place) for place in sorted(found) if place not in deleted]
    return [Step("delete", *place) for place in deleted] + sorted(rest, key=lambda step: step.action == "keep")


def _action(table: Table) -> str:
    return "mask" if table.on_forget != "keep" and table.personal else "keep"


def apply(tables: list[Table], data: Data, steps: list[Step]) -> Data:
    by_name = {table.name: table for table in tables}
    actions = {(step.table, step.key): step.action for step in steps}
    result: Data = {}
    for name, rows in data.items():
        table = by_name[name]
        result[name] = []
        for row in rows:
            action = actions.get((name, row[table.key]), "keep")
            if action == "mask":
                result[name].append(row | dict.fromkeys(table.personal))
            elif action == "keep":
                result[name].append(dict(row))
    return result
