import hashlib
import sqlite3

import pytest
from inbox import Report, load_new, total

HEAD = "day,shop,cents\n"


@pytest.fixture
def conn():
    return sqlite3.connect(":memory:")


def put(folder, name, *cents):
    (folder / name).write_text(HEAD + "".join(f"2031-05-01,north,{c}\n" for c in cents), newline="")


def files(conn):
    return conn.execute("SELECT name, rows FROM files ORDER BY name").fetchall()


def test_an_empty_folder(conn, tmp_path):
    assert load_new(conn, tmp_path) == Report()
    assert total(conn) == 0
    assert files(conn) == []


def test_only_csv_files_in_order(conn, tmp_path):
    for name in ["b.csv", "a.csv", "c.txt"]:
        put(tmp_path, name, ord(name[0]))
    assert load_new(conn, tmp_path).loaded == ["a.csv", "b.csv"]
    data = (tmp_path / "a.csv").read_bytes()
    assert conn.execute("SELECT checksum FROM files WHERE name = 'a.csv'").fetchone()[0] == hashlib.sha256(data).hexdigest()
    assert conn.execute("SELECT * FROM sales WHERE file = 'a.csv'").fetchall() == [("a.csv", "2031-05-01", "north", 97)]


def test_a_corrected_file(conn, tmp_path):
    put(tmp_path, "a.csv", 100, 200)
    put(tmp_path, "b.csv", 5)
    load_new(conn, tmp_path)
    put(tmp_path, "a.csv", 100, 250, 1)
    assert load_new(conn, tmp_path) == Report(corrected=["a.csv"], skipped=["b.csv"])
    assert total(conn) == 356
    assert files(conn) == [("a.csv", 3), ("b.csv", 1)]


def test_a_copy_is_not_loaded(conn, tmp_path):
    put(tmp_path, "a.csv", 100)
    put(tmp_path, "a (copy).csv", 100)
    assert load_new(conn, tmp_path) == Report(loaded=["a (copy).csv"], skipped=["a.csv"])
    put(tmp_path, "z.csv", 100)
    assert load_new(conn, tmp_path).skipped == ["a (copy).csv", "a.csv", "z.csv"]
    assert files(conn) == [("a (copy).csv", 1)]
    assert total(conn) == 100


@pytest.mark.parametrize("text", [HEAD + "2031-05-01,north,5\n2031-05-01,north,five\n", "day,shop\n2031-05-01,north\n", HEAD + "2031-05-01,north\n"])
def test_all_or_nothing(conn, tmp_path, text):
    put(tmp_path, "a.csv", 100)
    load_new(conn, tmp_path)
    (tmp_path / "a.csv").write_text(text)
    put(tmp_path, "b.csv", 1)
    assert load_new(conn, tmp_path) == Report(loaded=["b.csv"], failed=["a.csv"])
    assert total(conn) == 101
    assert files(conn) == [("a.csv", 1), ("b.csv", 1)]
    put(tmp_path, "a.csv", 7)
    assert load_new(conn, tmp_path).corrected == ["a.csv"]
    assert total(conn) == 8


def test_a_crash_in_the_middle(tmp_path):
    database = tmp_path / "db.sqlite"
    conn = sqlite3.connect(database)
    load_new(conn, tmp_path)
    conn.execute("CREATE TRIGGER crash BEFORE INSERT ON files BEGIN SELECT RAISE(ABORT, 'power cut'); END")
    conn.commit()
    put(tmp_path, "a.csv", 100)
    with pytest.raises(sqlite3.Error):
        load_new(conn, tmp_path)
    conn.close()
    conn = sqlite3.connect(database)
    assert total(conn) == 0, "rows without a line in files"
    conn.execute("DROP TRIGGER crash")
    assert load_new(conn, tmp_path).loaded == ["a.csv"]
    assert total(conn) == 100
