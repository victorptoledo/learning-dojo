import pyarrow as pa
from evolving import Table


def test_old_rows_have_nothing_in_the_new_column(tmp_path):
    table = Table(tmp_path, [("name", pa.string())])
    table.append(pa.table({"name": ["Ada"]}))
    table.add_column("age", pa.int32())
    table.append(pa.table({"name": ["Bob"], "age": pa.array([40], pa.int32())}))
    assert table.read().to_pylist() == [{"name": "Ada", "age": None}, {"name": "Bob", "age": 40}]
