import csv
import hashlib
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Report:
    loaded: list[str] = field(default_factory=list)
    corrected: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)


def _create_tables(conn: sqlite3.Connection) -> None:
    with conn:
        conn.execute("CREATE TABLE IF NOT EXISTS sales (file TEXT, day TEXT, shop TEXT, cents INTEGER)")
        conn.execute("CREATE TABLE IF NOT EXISTS files (name TEXT PRIMARY KEY, checksum TEXT, rows INTEGER)")


def _read(name: str, data: bytes) -> list[tuple[str, str, str, int]]:
    rows = csv.DictReader(data.decode("utf-8-sig").splitlines())
    return [(name, row["day"], row["shop"], int(row["cents"])) for row in rows]


def _replace(conn: sqlite3.Connection, name: str, checksum: str, rows: list[tuple[str, str, str, int]]) -> None:
    with conn:
        conn.execute("DELETE FROM sales WHERE file = ?", (name,))
        conn.executemany("INSERT INTO sales VALUES (?, ?, ?, ?)", rows)
        conn.execute("INSERT OR REPLACE INTO files VALUES (?, ?, ?)", (name, checksum, len(rows)))


def load_new(conn: sqlite3.Connection, folder: Path) -> Report:
    _create_tables(conn)
    report = Report()
    for path in sorted(folder.glob("*.csv")):
        data = path.read_bytes()
        checksum = hashlib.sha256(data).hexdigest()
        if conn.execute("SELECT 1 FROM files WHERE checksum = ?", (checksum,)).fetchone():
            report.skipped.append(path.name)
            continue
        known = conn.execute("SELECT 1 FROM files WHERE name = ?", (path.name,)).fetchone()
        try:
            rows = _read(path.name, data)
        except (KeyError, ValueError, TypeError):
            report.failed.append(path.name)
            continue
        _replace(conn, path.name, checksum, rows)
        (report.corrected if known else report.loaded).append(path.name)
    return report


def total(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT coalesce(sum(cents), 0) FROM sales").fetchone()[0]
