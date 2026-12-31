from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq


@dataclass(frozen=True)
class FileInfo:
    name: str
    rows: int
    stats: dict[str, tuple[Any, Any] | None]


@dataclass
class Manifest:
    files: list[FileInfo] = field(default_factory=list)


def _range(column: pa.ChunkedArray) -> tuple[Any, Any] | None:
    ends = pc.min_max(column).as_py()
    return None if ends["min"] is None else (ends["min"], ends["max"])


def _sorted(table: pa.Table, column: str) -> pa.Table:
    # The number of the row as a second key keeps the order of equal values.
    numbered = pa.table({"value": table[column], "row": pa.array(range(table.num_rows), pa.int64())})
    return table.take(pc.sort_indices(numbered, sort_keys=[("value", "ascending"), ("row", "ascending")]))


def write_files(table: pa.Table, folder: Path, sort_by: str | None, rows_per_file: int) -> Manifest:
    if sort_by is not None:
        table = _sorted(table, sort_by)
    folder.mkdir(parents=True, exist_ok=True)
    manifest = Manifest()
    for number, start in enumerate(range(0, table.num_rows, rows_per_file)):
        part = table.slice(start, rows_per_file)
        name = f"part-{number:05d}.parquet"
        pq.write_table(part, folder / name)
        manifest.files.append(FileInfo(name, part.num_rows, {c: _range(part[c]) for c in part.column_names}))
    return manifest


def files_for(manifest: Manifest, column: str, low: Any, high: Any) -> list[str]:
    ranges = [(file.name, file.stats[column]) for file in manifest.files]
    return [name for name, ends in ranges if ends is not None and ends[0] <= high and ends[1] >= low]


def read_range(
    folder: Path, manifest: Manifest, column: str, low: Any, high: Any, columns: list[str] | None = None
) -> pa.Table:
    if not manifest.files:
        raise ValueError("the manifest has no files")
    names = files_for(manifest, column, low, high)
    wanted = columns if columns is not None else pq.read_schema(folder / manifest.files[0].name).names
    if not names:
        # Any file knows the types of the columns.
        return pq.read_schema(folder / manifest.files[0].name).empty_table().select(wanted)
    needed = list(dict.fromkeys([*wanted, column]))
    # A ParquetFile reads exactly this file, and no names of folders become columns.
    table = pa.concat_tables([pq.ParquetFile(folder / name).read(columns=needed) for name in names])
    inside = pc.and_(pc.greater_equal(table[column], low), pc.less_equal(table[column], high))
    return table.filter(inside).select(wanted)


def overlap(manifest: Manifest, column: str) -> float:
    ranges = [ends for file in manifest.files if (ends := file.stats[column]) is not None]
    if not ranges:
        return 0.0
    return sum(low <= value <= high for value, _ in ranges for low, high in ranges) / len(ranges)
