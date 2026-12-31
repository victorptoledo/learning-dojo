from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyarrow as pa


@dataclass(frozen=True)
class FileInfo:
    name: str
    rows: int
    stats: dict[str, tuple[Any, Any] | None]


@dataclass
class Manifest:
    files: list[FileInfo] = field(default_factory=list)


def write_files(table: pa.Table, folder: Path, sort_by: str | None, rows_per_file: int) -> Manifest:
    raise NotImplementedError("todo")


def files_for(manifest: Manifest, column: str, low: Any, high: Any) -> list[str]:
    raise NotImplementedError("todo")


def read_range(
    folder: Path, manifest: Manifest, column: str, low: Any, high: Any, columns: list[str] | None = None
) -> pa.Table:
    raise NotImplementedError("todo")


def overlap(manifest: Manifest, column: str) -> float:
    raise NotImplementedError("todo")
