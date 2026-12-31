import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from evolving import Table

S, I32, I64, F32, F64 = pa.string(), pa.int32(), pa.int64(), pa.float32(), pa.float64()


@pytest.fixture
def table(tmp_path):
    table = Table(tmp_path / "users", [("name", S), ("email", S), ("points", I32)])
    table.append(pa.table({"points": pa.array([5, None], I32), "name": ["Ada", "Bob"], "email": ["a@x", "b@x"]}))
    return table


def test_the_order_of_columns_and_rows(table):
    table.append(pa.table({"name": ["Cleo"], "email": ["c@x"], "points": pa.array([7], I32)}))
    assert table.read().to_pydict() == {"name": ["Ada", "Bob", "Cleo"], "email": ["a@x", "b@x", "c@x"], "points": [5, None, 7]}
    assert table.read().schema.types == [S, S, I32]


def test_the_ids_are_in_the_file(table, tmp_path):
    schema = pq.read_schema(tmp_path / "users" / "part-00000.parquet")
    assert {f.name: f.metadata[b"PARQUET:field_id"] for f in schema} == {"name": b"1", "email": b"2", "points": b"3"}


def test_the_dropped_column_does_not_come_back(table):
    table.drop_column("email")
    assert table.read().column_names == ["name", "points"]
    table.add_column("email", S)
    assert table.read().to_pylist()[0] == {"name": "Ada", "points": 5, "email": None}
    table.append(pa.table({"name": ["Cleo"], "points": pa.array([7], I32), "email": ["new"]}))
    assert table.read()["email"].to_pylist() == [None, None, "new"]


def test_names_that_change_places(table):
    table.rename_column("name", "x")
    table.rename_column("email", "name")
    table.rename_column("x", "email")
    assert table.read().to_pylist()[0] == {"email": "Ada", "name": "a@x", "points": 5}
    table.rename_column("points", "points")


def test_wider_numbers(table):
    table.widen_column("points", I64)
    table.append(pa.table({"name": ["Cleo"], "email": ["c@x"], "points": pa.array([2**40], I64)}))
    assert table.read()["points"].to_pylist() == [5, None, 2**40]
    assert table.read()["points"].type == I64
    for bad in (I32, I64, F64, S):
        with pytest.raises(ValueError):
            table.widen_column("points", bad)
    table.add_column("score", F32)
    table.widen_column("score", F64)
    table.add_column("n", I32)
    table.widen_column("n", F64)
    assert table.read().schema.types == [S, S, I64, F64, F64]


def test_old_files_stay_as_they_are(table, tmp_path):
    path = tmp_path / "users" / "part-00000.parquet"
    before = path.read_bytes()
    table.widen_column("points", F64)
    table.rename_column("points", "score")
    table.drop_column("name")
    table.add_column("age", I32)
    assert table.read().to_pylist() == [{"email": "a@x", "score": 5.0, "age": None}, {"email": "b@x", "score": None, "age": None}]
    assert path.read_bytes() == before


def test_all_columns_are_new(table):
    for name in ("name", "email", "points"):
        table.drop_column(name)
    table.add_column("fresh", S)
    assert table.read().to_pylist() == [{"fresh": None}, {"fresh": None}]


def test_what_is_refused(table):
    good = {"name": ["C"], "email": ["c"], "points": pa.array([1], I32)}
    for bad in ({"name": ["C"]}, good | {"more": [1]}, good | {"points": pa.array([1], I64)}):
        with pytest.raises(ValueError):
            table.append(pa.table(bad))
    for action in (lambda: table.add_column("name", S), lambda: table.rename_column("email", "name")):
        with pytest.raises(ValueError):
            action()
    for action in (lambda: table.drop_column("x"), lambda: table.rename_column("x", "y"), lambda: table.widen_column("x", I64)):
        with pytest.raises(KeyError):
            action()
    assert table.read().num_rows == 2


def test_a_new_table(tmp_path):
    read = Table(tmp_path, [("a", I32)]).read()
    assert (read.num_rows, read.schema.names, read.schema.types) == (0, ["a"], [I32])
