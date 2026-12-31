import sqlite3
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Report:
    loaded: list[str] = field(default_factory=list)
    corrected: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)


def load_new(conn: sqlite3.Connection, folder: Path) -> Report:
    raise NotImplementedError("todo")


def total(conn: sqlite3.Connection) -> int:
    raise NotImplementedError("todo")
