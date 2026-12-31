import pyarrow as pa
from clustered import files_for, write_files


def test_one_customer_is_in_one_file(tmp_path):
    table = pa.table({"customer": [3, 1, 4, 2], "cents": [30, 10, 40, 20]})
    manifest = write_files(table, tmp_path, "customer", rows_per_file=2)
    assert [file.stats["customer"] for file in manifest.files] == [(1, 2), (3, 4)]
    assert files_for(manifest, "customer", 3, 3) == ["part-00001.parquet"]
