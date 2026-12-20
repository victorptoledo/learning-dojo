"""Turns a collection of JSON documents into relational tables. See README.md."""

from dataclasses import dataclass


@dataclass
class Table:
    name: str
    columns: list[tuple[str, str]]
    rows: list[tuple]
    widened: list[str]


def flatten(docs: list[dict], name: str) -> dict[str, Table]:
    # A first try: top-level scalar fields only, every column typed as string.
    columns = sorted({field for doc in docs for field, value in doc.items() if not isinstance(value, (dict, list))})
    rows = [tuple(doc.get(column) for column in columns) for doc in docs]
    return {name: Table(name, [(column, "string") for column in columns], rows, [])}
