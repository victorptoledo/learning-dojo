from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa


@dataclass(frozen=True)
class Column:
    id: int
    name: str
    type: pa.DataType


class Table:
    def __init__(self, folder: Path, columns: list[tuple[str, pa.DataType]]) -> None:
        raise NotImplementedError("todo")

    def append(self, data: pa.Table) -> None:
        raise NotImplementedError("todo")

    def add_column(self, name: str, type: pa.DataType) -> None:
        raise NotImplementedError("todo")

    def rename_column(self, old: str, new: str) -> None:
        raise NotImplementedError("todo")

    def drop_column(self, name: str) -> None:
        raise NotImplementedError("todo")

    def widen_column(self, name: str, type: pa.DataType) -> None:
        raise NotImplementedError("todo")

    def read(self) -> pa.Table:
        raise NotImplementedError("todo")
