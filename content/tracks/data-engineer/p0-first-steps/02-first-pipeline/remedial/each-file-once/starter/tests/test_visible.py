import sqlite3

from inbox import Report, load_new, total


def test_two_nights(tmp_path):
    conn = sqlite3.connect(":memory:")
    (tmp_path / "a.csv").write_text("day,shop,cents\n2031-05-01,north,500\n")
    assert load_new(conn, tmp_path) == Report(loaded=["a.csv"])
    (tmp_path / "b.csv").write_text("day,shop,cents\n2031-05-02,north,700\n")
    assert load_new(conn, tmp_path) == Report(loaded=["b.csv"], skipped=["a.csv"])
    assert total(conn) == 1200
