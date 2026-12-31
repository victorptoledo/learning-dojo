import random

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from clustered import FileInfo, Manifest, files_for, overlap, read_range, write_files

SALES = pa.table(
    {
        "customer": pa.array(["cleo", "ada", None, "bob", "ada", "dan", "bob"]),
        "cents": pa.array([1, 2, 3, 4, 5, 6, 7], pa.int64()),
        "note": pa.array([None, "x", None, None, None, None, "y"], pa.string()),
    }
)


def test_the_files_and_the_manifest(tmp_path):
    manifest = write_files(SALES, tmp_path / "new" / "folder", "customer", 3)
    assert [f.name for f in manifest.files] == ["part-00000.parquet", "part-00001.parquet", "part-00002.parquet"]
    assert [f.rows for f in manifest.files] == [3, 3, 1]
    first = pq.read_table(tmp_path / "new" / "folder" / "part-00000.parquet")
    assert first.to_pydict() == {"customer": ["ada", "ada", "bob"], "cents": [2, 5, 4], "note": ["x", None, None]}
    assert manifest.files[0].stats == {"customer": ("ada", "bob"), "cents": (2, 5), "note": ("x", "x")}
    assert manifest.files[2].stats == {"customer": None, "cents": (3, 3), "note": None}


def test_without_sorting(tmp_path):
    manifest = write_files(SALES, tmp_path, None, 4)
    assert pq.read_table(tmp_path / "part-00000.parquet")["cents"].to_pylist() == [1, 2, 3, 4]
    assert len(manifest.files) == 2


def test_which_files():
    manifest = Manifest([FileInfo("a", 1, {"x": (1, 5)}), FileInfo("b", 1, {"x": (5, 9)}), FileInfo("c", 1, {"x": None})])
    assert files_for(manifest, "x", 5, 5) == ["a", "b"]
    assert files_for(manifest, "x", 6, 100) == ["b"]
    assert files_for(manifest, "x", 0, 1) == ["a"]
    assert files_for(manifest, "x", 0, 100) == ["a", "b"]
    assert files_for(manifest, "x", 10, 20) == []


def test_reading_only_these_files(tmp_path):
    manifest = write_files(SALES, tmp_path, "customer", 3)
    (tmp_path / "part-00001.parquet").unlink()
    (tmp_path / "part-00002.parquet").unlink()
    assert read_range(tmp_path, manifest, "customer", "ada", "ada").to_pydict() == {
        "customer": ["ada", "ada"],
        "cents": [2, 5],
        "note": ["x", None],
    }


def test_some_columns(tmp_path):
    manifest = write_files(SALES, tmp_path, "customer", 3)
    found = read_range(tmp_path, manifest, "customer", "b", "cleo", columns=["cents"])
    assert found.column_names == ["cents"]
    assert found["cents"].to_pylist() == [4, 7, 1]
    assert read_range(tmp_path, manifest, "cents", 3, 4, ["note", "customer"]).to_pylist() == [{"note": None, "customer": "bob"}, {"note": None, "customer": None}]


def test_nothing_found(tmp_path):
    manifest = write_files(SALES, tmp_path, "customer", 3)
    found = read_range(tmp_path, manifest, "customer", "x", "z", ["cents"])
    assert (found.num_rows, found.schema) == (0, pa.schema([("cents", pa.int64())]))
    empty = write_files(SALES.slice(0, 0), tmp_path / "empty", "customer", 3)
    assert empty.files == []
    with pytest.raises(ValueError):
        read_range(tmp_path, empty, "customer", "a", "b")


def test_a_folder_with_an_equals_sign(tmp_path):
    folder = tmp_path / "shop=5"
    manifest = write_files(SALES, folder, "customer", 3)
    assert read_range(folder, manifest, "customer", "a", "z").column_names == ["customer", "cents", "note"]


def test_how_good_the_sorting_is(tmp_path):
    numbers = list(range(1000))
    random.Random(1).shuffle(numbers)
    table = pa.table({"n": numbers})
    assert overlap(write_files(table, tmp_path / "a", "n", 100), "n") == 1.0
    assert overlap(write_files(table, tmp_path / "b", None, 100), "n") > 4
    assert overlap(Manifest([FileInfo("a", 1, {"x": (1, 5)}), FileInfo("b", 1, {"x": (5, 9)}), FileInfo("c", 1, {"x": None})]), "x") == 1.5
    assert overlap(Manifest(), "x") == 0.0
