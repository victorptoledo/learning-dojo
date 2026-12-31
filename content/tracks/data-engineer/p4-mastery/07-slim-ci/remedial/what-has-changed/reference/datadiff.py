from dataclasses import dataclass, field
from typing import Any

Row = dict[str, Any]
Key = tuple[Any, ...]
EXAMPLES = 3


@dataclass
class Diff:
    added: list[Key] = field(default_factory=list)
    removed: list[Key] = field(default_factory=list)
    changed: dict[str, list[Key]] = field(default_factory=dict)
    new_columns: list[str] = field(default_factory=list)
    lost_columns: list[str] = field(default_factory=list)
    same: int = 0


def _by_key(rows: list[Row], key: list[str]) -> dict[Key, Row]:
    result: dict[Key, Row] = {}
    for row in rows:
        values = tuple(row[column] for column in key)
        if values in result:
            raise ValueError(f"the key {values} is there twice")
        result[values] = row
    return result


def _is_number(value: Any) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def _is_same(a: Any, b: Any, tolerance: float) -> bool:
    if _is_number(a) and _is_number(b):
        return a == b or abs(a - b) <= tolerance
    return type(a) is type(b) and a == b


def diff(before: list[Row], after: list[Row], key: list[str], tolerance: float = 0.0) -> Diff:
    old, new = _by_key(before, key), _by_key(after, key)
    result = Diff(added=sorted(new.keys() - old.keys()), removed=sorted(old.keys() - new.keys()))
    if not before or not after:
        return result
    result.new_columns = sorted(after[0].keys() - before[0].keys())
    result.lost_columns = sorted(before[0].keys() - after[0].keys())
    both = sorted(old.keys() & new.keys())
    for column in before[0]:
        if column in after[0]:
            keys = [k for k in both if not _is_same(old[k][column], new[k][column], tolerance)]
            if keys:
                result.changed[column] = keys
    result.same = len(both) - _changed_rows(result)
    return result


def _changed_rows(result: Diff) -> int:
    return len({key for keys in result.changed.values() for key in keys})


def _rows(count: int) -> str:
    return f"{count} row" if count == 1 else f"{count} rows"


def report(result: Diff) -> str:
    if result == Diff(same=result.same):
        return "no differences"
    lines = [
        f"{_rows(len(result.added))} added, {_rows(len(result.removed))} removed, "
        f"{_rows(_changed_rows(result))} changed, {_rows(result.same)} the same"
    ]
    if result.new_columns:
        lines.append("column added: " + ", ".join(result.new_columns))
    if result.lost_columns:
        lines.append("column lost: " + ", ".join(result.lost_columns))
    for column, keys in result.changed.items():
        examples = ", ".join("/".join(map(str, key)) for key in keys[:EXAMPLES])
        lines.append(f"{column}: {_rows(len(keys))}, for example {examples}")
    return "\n".join(lines)
