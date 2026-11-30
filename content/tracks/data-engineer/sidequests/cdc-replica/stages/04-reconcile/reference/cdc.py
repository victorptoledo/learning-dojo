"""Keep a SQLite replica of the customers table from a stream of change events. See README.md."""

import re
import sqlite3
from dataclasses import dataclass

CHANGE_OPS = ("c", "r", "u", "d")
TX_OPS = ("begin", "commit", "rollback")
TYPES = ("TEXT", "INTEGER", "REAL")
COLUMN_NAME = re.compile(r"[a-z][a-z0-9_]*\Z")


@dataclass(frozen=True)
class Applied:
    applied: int
    skipped: int


@dataclass(frozen=True)
class Diff:
    missing: list[int]
    extra: list[int]
    changed: list[int]


class Replica:
    def __init__(self, db_path):
        self.db = sqlite3.connect(db_path, isolation_level=None)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS customers "
            "(id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT, _lsn INTEGER NOT NULL)"
        )
        self.db.execute("CREATE TABLE IF NOT EXISTS _cdc_tombstones (id INTEGER PRIMARY KEY, _lsn INTEGER NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS _cdc_state (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
        self.open = {}  # tx -> (begin lsn, buffered changes)

    def close(self):
        self.db.close()

    def columns(self):
        return [row[1] for row in self.db.execute("PRAGMA table_info(customers)") if row[1] not in ("id", "_lsn")]

    def checkpoint(self):
        row = self.db.execute("SELECT value FROM _cdc_state WHERE name = 'checkpoint'").fetchone()
        return row[0] if row else 0

    def apply(self, events):
        events = list(events)
        self._validate(events)
        saved = {tx: (begin, list(changes)) for tx, (begin, changes) in self.open.items()}
        applied = skipped = 0
        highest = self.checkpoint()
        self.db.execute("BEGIN")
        try:
            for event in events:
                op, tx = event["op"], event.get("tx")
                highest = max(highest, event["lsn"])
                if op == "begin":
                    self.open[tx] = (event["lsn"], [])
                elif op == "commit":
                    for change in self.open.pop(tx)[1]:
                        done = self._change(change)
                        applied += done
                        skipped += 1 - done
                elif op == "rollback":
                    del self.open[tx]
                elif op == "schema":
                    self._schema(event)
                elif tx is not None:
                    self.open[tx][1].append(event)
                else:
                    done = self._change(event)
                    applied += done
                    skipped += 1 - done
            if self.open:
                highest = min(begin for begin, _ in self.open.values()) - 1
            self.db.execute(
                "INSERT INTO _cdc_state (name, value) VALUES ('checkpoint', ?) "
                "ON CONFLICT (name) DO UPDATE SET value = excluded.value",
                (highest,),
            )
            self.db.execute("COMMIT")
        except BaseException:
            self.db.execute("ROLLBACK")
            self.open = saved
            raise
        return Applied(applied, skipped)

    def reconcile(self, source_rows):
        columns = self.columns()
        select = ", ".join(f'"{c}"' for c in columns)
        replica = {row[0]: tuple(row[1:]) for row in self.db.execute(f"SELECT id, {select} FROM customers")}
        source = {row["id"]: tuple(row.get(c) for c in columns) for row in source_rows}
        return Diff(
            missing=sorted(source.keys() - replica.keys()),
            extra=sorted(replica.keys() - source.keys()),
            changed=sorted(key for key in source.keys() & replica.keys() if source[key] != replica[key]),
        )

    def repair_events(self, source_rows, lsn):
        diff = self.reconcile(source_rows)
        by_id = {row["id"]: row for row in source_rows}
        columns = self.columns()
        events = [
            {"lsn": lsn, "op": "r", "key": {"id": key}, "after": {c: by_id[key].get(c) for c in columns}}
            for key in sorted(diff.missing + diff.changed)
        ]
        events += [{"lsn": lsn, "op": "d", "key": {"id": key}} for key in diff.extra]
        return events

    def _validate(self, events):
        open_tx = set(self.open)
        columns = set(self.columns())
        for number, event in enumerate(events, 1):

            def bad(message):
                raise ValueError(f"event {number}: {message}")

            if not isinstance(event, dict):
                bad("not an object")
            lsn = event.get("lsn")
            if type(lsn) is not int or lsn < 1:
                bad("lsn must be a positive integer")
            op, tx = event.get("op"), event.get("tx")
            if op in TX_OPS:
                if tx is None:
                    bad(f"{op} without tx")
                if op == "begin":
                    if tx in open_tx:
                        bad(f"transaction {tx} already begun")
                    open_tx.add(tx)
                else:
                    if tx not in open_tx:
                        bad(f"transaction {tx} not begun")
                    open_tx.discard(tx)
            elif op == "schema":
                if tx is not None:
                    bad("schema change inside a transaction")
                add = event.get("add")
                if not isinstance(add, dict) or not add:
                    bad("schema change without columns")
                for name, kind in add.items():
                    if not isinstance(name, str) or not COLUMN_NAME.match(name):
                        bad(f"bad column name {name!r}")
                    if kind not in TYPES:
                        bad(f"bad column type {kind!r}")
                    columns.add(name)
            elif op in CHANGE_OPS:
                if tx is not None and tx not in open_tx:
                    bad(f"transaction {tx} not begun")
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

    def _schema(self, event):
        existing = set(self.columns())
        for name, kind in event["add"].items():
            if name not in existing:
                self.db.execute(f'ALTER TABLE customers ADD COLUMN "{name}" {kind}')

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
