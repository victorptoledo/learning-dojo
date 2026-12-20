"""Turns a collection of JSON documents into relational tables. See README.md."""

import json
from dataclasses import dataclass


@dataclass
class Table:
    name: str
    columns: list[tuple[str, str]]
    rows: list[tuple]
    widened: list[str]


def _type(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "string"
    raise ValueError(f"unsupported value {value!r}")


def _column_type(seen: set[str]) -> str:
    seen = seen - {"null"}
    if not seen:
        return "null"
    if len(seen) == 1:
        return next(iter(seen))
    if seen == {"int", "float"}:
        return "float"
    return "string"


def _convert(value, column_type: str):
    if value is None:
        return None
    if column_type == "float" and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    if column_type == "string" and not isinstance(value, str):
        return json.dumps(value)
    return value


def flatten(docs: list[dict], name: str) -> dict[str, Table]:
    raw: dict[str, tuple[list[str], list[dict]]] = {name: (["_id"], [])}

    def walk(obj: dict, prefix: str, row: dict, table: str, key) -> None:
        for field, value in obj.items():
            if table == name and prefix == "" and field == "_id":
                continue
            path = prefix + field
            if isinstance(value, dict):
                walk(value, path + ".", row, table, key)
            elif isinstance(value, list):
                child = f"{table}__{path}"
                for index, element in enumerate(value):
                    rows = raw.setdefault(child, (["_parent_id", "_index"], []))[1]
                    child_row = {"_parent_id": key, "_index": index}
                    if isinstance(element, dict):
                        walk(element, "", child_row, child, f"{key}.{index}")
                    else:
                        _type(element)
                        child_row["value"] = element
                    rows.append(child_row)
            else:
                _type(value)
                row[path] = value

    for doc in docs:
        if "_id" not in doc:
            raise ValueError("every document needs an _id")
        row = {"_id": doc["_id"]}
        walk(doc, "", row, name, doc["_id"])
        raw[name][1].append(row)

    tables = {}
    for table_name, (keys, rows) in raw.items():
        others = sorted({column for row in rows for column in row} - set(keys))
        columns, widened = [], []
        for column in keys + others:
            seen = {_type(row.get(column)) for row in rows}
            column_type = _column_type(seen)
            if len(seen - {"null"}) > 1:
                widened.append(column)
            columns.append((column, column_type))
        types = dict(columns)
        table_rows = [tuple(_convert(row.get(column), types[column]) for column, _ in columns) for row in rows]
        tables[table_name] = Table(table_name, columns, table_rows, sorted(widened))
    return tables
