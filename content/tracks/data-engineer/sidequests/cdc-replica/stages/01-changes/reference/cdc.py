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
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS customers "
            "(id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT, _lsn INTEGER NOT NULL)"
        )
        self.db.execute("CREATE TABLE IF NOT EXISTS _cdc_tombstones (id INTEGER PRIMARY KEY, _lsn INTEGER NOT NULL)")

    def close(self):
        self.db.close()

    def columns(self):
        return [row[1] for row in self.db.execute("PRAGMA table_info(customers)") if row[1] not in ("id", "_lsn")]

    def apply(self, events):
        events = list(events)
        self._validate(events)
        applied = skipped = 0
        self.db.execute("BEGIN")
        try:
            for event in events:
                done = self._change(event)
                applied += done
                skipped += 1 - done
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            raise
        return Applied(applied, skipped)

    def _validate(self, events):
        columns = set(self.columns())
        for number, event in enumerate(events, 1):

            def bad(message):
                raise ValueError(f"event {number}: {message}")

            if not isinstance(event, dict):
                bad("not an object")
            lsn = event.get("lsn")
            if type(lsn) is not int or lsn < 1:
                bad("lsn must be a positive integer")
            op = event.get("op")
            if op in CHANGE_OPS:
                key = event.get("key")
                if not isinstance(key, dict) or type(key.get("id")) is not int:
                    bad("missing key")
                if op != "d":
                    after = event.get("after")
                    if not isinstance(after, dict):
                        bad("missing after")
                    for name in after:
                        if name != "id" and name not in columns:
                            bad(f"unknown column {name}")
            else:
                bad(f"unknown op {op!r}")

    def _change(self, event):
        """Applies one change unless the key already holds a newer one; 1 when applied, 0 when skipped."""
        key, lsn = event["key"]["id"], event["lsn"]
        seen = [
            row[0]
            for table in ("customers", "_cdc_tombstones")
            for row in self.db.execute(f"SELECT _lsn FROM {table} WHERE id = ?", (key,))
        ]
        if lsn <= max(seen, default=0):
            return 0
        if event["op"] == "d":
            self.db.execute("DELETE FROM customers WHERE id = ?", (key,))
            self.db.execute("INSERT OR REPLACE INTO _cdc_tombstones (id, _lsn) VALUES (?, ?)", (key, lsn))
            return 1
        columns = self.columns()
        names = ", ".join(f'"{c}"' for c in columns)
        marks = ", ".join("?" for _ in columns)
        values = [event["after"].get(c) for c in columns]
        self.db.execute(
            f"INSERT OR REPLACE INTO customers (id, {names}, _lsn) VALUES (?, {marks}, ?)", [key, *values, lsn]
        )
        self.db.execute("DELETE FROM _cdc_tombstones WHERE id = ?", (key,))
        return 1
