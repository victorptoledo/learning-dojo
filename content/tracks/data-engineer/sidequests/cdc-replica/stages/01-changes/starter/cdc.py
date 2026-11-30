"""Keep a SQLite replica of the customers table from a stream of change events. See README.md."""

import sqlite3
from dataclasses import dataclass

CHANGE_OPS = ("c", "r", "u", "d")


@dataclass(frozen=True)
class Applied:
    applied: int
    skipped: int


class Replica:
    def __init__(self, db_path):
        self.db = sqlite3.connect(db_path, isolation_level=None)
        # todo: create the customers table (and whatever you need to remember deletes)

    def close(self):
        self.db.close()

    def apply(self, events) -> Applied:
        raise NotImplementedError("todo: write apply")
