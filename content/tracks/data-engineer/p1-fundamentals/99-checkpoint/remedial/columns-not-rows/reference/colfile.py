import io
import json
from itertools import groupby
from typing import Any, BinaryIO

MAGIC = b"COL1"
LENGTH_BYTES = 4


def _key(value: Any) -> tuple[type, Any]:
    """Equal only for the same value of the same type."""
    return type(value), repr(value) if isinstance(value, float) else value


def _runs(values: list[Any]) -> dict[str, Any]:
    groups = [list(group) for _, group in groupby(values, key=_key)]
    return {"kind": "runs", "values": [group[0] for group in groups], "lengths": [len(group) for group in groups]}


def _dict(values: list[Any]) -> dict[str, Any]:
    different = {_key(value): value for value in values}
    place = {key: i for i, key in enumerate(different)}
    return {"kind": "dict", "values": list(different.values()), "places": [place[_key(value)] for value in values]}


def encode(values: list[Any]) -> dict[str, Any]:
    ways = [{"kind": "plain", "values": list(values)}, _runs(values), _dict(values)]
    return min(ways, key=lambda way: len(json.dumps(way)))


def decode(column: dict[str, Any]) -> list[Any]:
    values = column["values"]
    match column["kind"]:
        case "runs":
            return [value for value, length in zip(values, column["lengths"], strict=True) for _ in range(length)]
        case "dict":
            return [values[place] for place in column["places"]]
        case _:
            return list(values)


def _to_bytes(data: Any) -> bytes:
    return json.dumps(data, ensure_ascii=False).encode()


def write(file: BinaryIO, table: dict[str, list[Any]]) -> None:
    lengths = {len(values) for values in table.values()}
    if len(lengths) > 1:
        raise ValueError("the columns have different lengths")
    offset = file.write(MAGIC)
    places = {}
    for name, values in table.items():
        data = _to_bytes(encode(values))
        file.write(data)
        places[name] = [offset, len(data)]
        offset += len(data)
    footer = _to_bytes({"rows": lengths.pop() if lengths else 0, "columns": places})
    file.write(footer + len(footer).to_bytes(LENGTH_BYTES, "big") + MAGIC)


def _footer(file: BinaryIO) -> dict[str, Any]:
    end = file.seek(0, io.SEEK_END)
    tail_size = LENGTH_BYTES + len(MAGIC)
    if end < len(MAGIC) + tail_size:
        raise ValueError("this is no COL1 file")
    file.seek(0)
    start = file.read(len(MAGIC))
    file.seek(end - tail_size)
    tail = file.read(tail_size)
    if start != MAGIC or tail[LENGTH_BYTES:] != MAGIC:
        raise ValueError("this is no COL1 file")
    size = int.from_bytes(tail[:LENGTH_BYTES], "big")
    file.seek(end - tail_size - size)
    return json.loads(file.read(size))


def read(file: BinaryIO, columns: list[str] | None = None) -> dict[str, list[Any]]:
    places = _footer(file)["columns"]
    table = {}
    for name in places if columns is None else columns:
        offset, length = places[name]
        file.seek(offset)
        table[name] = decode(json.loads(file.read(length)))
    return table


def row_count(file: BinaryIO) -> int:
    return _footer(file)["rows"]
