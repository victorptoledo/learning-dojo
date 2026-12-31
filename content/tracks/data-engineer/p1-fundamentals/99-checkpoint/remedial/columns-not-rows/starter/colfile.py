from typing import Any, BinaryIO

MAGIC = b"COL1"


def encode(values: list[Any]) -> dict[str, Any]:
    raise NotImplementedError("todo")


def decode(column: dict[str, Any]) -> list[Any]:
    raise NotImplementedError("todo")


def write(file: BinaryIO, table: dict[str, list[Any]]) -> None:
    raise NotImplementedError("todo")


def read(file: BinaryIO, columns: list[str] | None = None) -> dict[str, list[Any]]:
    raise NotImplementedError("todo")


def row_count(file: BinaryIO) -> int:
    raise NotImplementedError("todo")
