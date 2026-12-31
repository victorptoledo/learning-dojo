from dataclasses import dataclass, replace
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

FIELD_ID = b"PARQUET:field_id"
SAFE = {(pa.int32(), pa.int64()), (pa.int32(), pa.float64()), (pa.float32(), pa.float64())}


@dataclass(frozen=True)
class Column:
    id: int
    name: str
    type: pa.DataType


class Table:
    def __init__(self, folder: Path, columns: list[tuple[str, pa.DataType]]) -> None:
        self._folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self._files: list[Path] = []
        self._columns: list[Column] = []
        self._next_id = 1
        for name, type in columns:
            self.add_column(name, type)

    def _place(self, name: str) -> int:
        for i, column in enumerate(self._columns):
            if column.name == name:
                return i
        raise KeyError(name)

    def _check_new(self, name: str) -> None:
        if any(column.name == name for column in self._columns):
            raise ValueError(f"there is already a column {name}")

    def append(self, data: pa.Table) -> None:
        expected = {column.name: column.type for column in self._columns}
        names = data.schema.names
        if len(names) != len(expected) or dict(zip(names, data.schema.types)) != expected:
            raise ValueError("the columns are not those of the table")
        fields = [pa.field(c.name, c.type, metadata={FIELD_ID: str(c.id)}) for c in self._columns]
        path = self._folder / f"part-{len(self._files):05d}.parquet"
        pq.write_table(data.select(list(expected)).cast(pa.schema(fields)), path)
        self._files.append(path)

    def add_column(self, name: str, type: pa.DataType) -> None:
        self._check_new(name)
        self._columns.append(Column(self._next_id, name, type))
        self._next_id += 1

    def rename_column(self, old: str, new: str) -> None:
        place = self._place(old)
        if new != old:
            self._check_new(new)
        self._columns[place] = replace(self._columns[place], name=new)

    def drop_column(self, name: str) -> None:
        del self._columns[self._place(name)]

    def widen_column(self, name: str, type: pa.DataType) -> None:
        place = self._place(name)
        if (self._columns[place].type, type) not in SAFE:
            raise ValueError(f"{self._columns[place].type} to {type} is not safe")
        self._columns[place] = replace(self._columns[place], type=type)

    def read(self) -> pa.Table:
        schema = pa.schema([(column.name, column.type) for column in self._columns])
        return pa.concat_tables([schema.empty_table(), *(self._read_file(path, schema) for path in self._files)])

    def _read_file(self, path: Path, schema: pa.Schema) -> pa.Table:
        file = pq.ParquetFile(path)
        name_in_file = {int(field.metadata[FIELD_ID]): field.name for field in file.schema_arrow}
        known = [name_in_file[column.id] for column in self._columns if column.id in name_in_file]
        data = file.read(columns=known)
        arrays = []
        for column in self._columns:
            if column.id in name_in_file:
                arrays.append(data[name_in_file[column.id]].cast(column.type))
            else:
                arrays.append(pa.nulls(file.metadata.num_rows, column.type))
        return pa.table(arrays, schema=schema)
