"""The error budget office: reference for stage 5. See the stage README."""

import argparse
import contextlib
import csv
import json
import re
import sqlite3
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

NAME = re.compile(r"[a-z][a-z0-9-]*")
KEYS = {"name", "service", "owner", "objective", "window_days", "kind", "slice_good", "min_bad"}


class SpecError(ValueError):
    """The specification is wrong; `errors` has every problem found."""

    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


@dataclass(frozen=True)
class Slo:
    name: str
    service: str
    owner: str
    objective: float
    window_days: int = 30
    kind: str = "events"
    slice_good: float | None = None
    min_bad: int = 1

    @property
    def allowed(self):
        """The share that may be bad, such as 0.001."""
        return round(1 - self.objective / 100, 9)


def is_number(value):
    return isinstance(value, int | float) and not isinstance(value, bool)


def is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def problems(entry):
    """What is wrong with one entry, in the order of the fields."""
    if not isinstance(entry.get("name"), str) or not NAME.fullmatch(entry["name"]):
        yield "name must be lower case words with hyphens"
    for key in ("service", "owner"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            yield f"{key} is missing"
    objective = entry.get("objective")
    if not is_number(objective) or not 0 < objective < 100:
        yield "objective must be a percentage between 0 and 100, both excluded"
    if not is_count(entry.get("window_days", 30)) or entry.get("window_days", 30) > 90:
        yield "window_days must be a whole number from 1 to 90"
    kind = entry.get("kind", "events")
    if kind not in ("events", "slices"):
        yield "kind must be events or slices"
    good = entry.get("slice_good")
    if kind == "slices" and (not is_number(good) or not 0 < good <= 100):
        yield "slice_good must be a percentage above 0 when kind is slices"
    if kind == "events" and good is not None:
        yield "slice_good is only for slices"
    if not is_count(entry.get("min_bad", 1)):
        yield "min_bad must be a whole number from 1"
    for key in sorted(entry.keys() - KEYS):
        yield f"unknown field {key}"


def load_spec(text):
    """The objectives in a TOML text, by name."""
    try:
        document = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise SpecError([f"not TOML: {error}"]) from None
    entries = document.get("slo")
    if not isinstance(entries, list) or not entries:
        raise SpecError(["no [[slo]] found"])
    errors, slos = [], {}
    for position, entry in enumerate(entries, 1):
        name = entry.get("name")
        label = name if isinstance(name, str) and name else f"slo {position}"
        found = list(problems(entry))
        if name in slos:
            found.append("the name is used twice")
        errors += [f"{label}: {problem}" for problem in found]
        if not found:
            slos[name] = Slo(**entry)
    if errors:
        raise SpecError(errors)
    return slos


SCHEMA = """
CREATE TABLE IF NOT EXISTS counts (
    slo TEXT NOT NULL,
    minute INTEGER NOT NULL,
    good INTEGER NOT NULL,
    total INTEGER NOT NULL CHECK (total >= good AND good >= 0),
    PRIMARY KEY (slo, minute)
) STRICT, WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS exclusions (
    id INTEGER PRIMARY KEY,
    slo TEXT NOT NULL,
    first INTEGER NOT NULL,
    last INTEGER NOT NULL CHECK (last > first),
    by TEXT NOT NULL,
    reason TEXT NOT NULL
) STRICT;
"""
# Minutes of a window: after its start, up to and including its end, and not excluded.
IN_WINDOW = """
    FROM counts
    WHERE slo = :slo AND minute > :start AND minute <= :end AND total > 0
      AND NOT EXISTS (
        SELECT 1 FROM exclusions AS x
        WHERE x.slo = counts.slo AND counts.minute > x.first AND counts.minute <= x.last
      )
"""


class Store:
    """Good and total events per objective and minute, in SQLite."""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def add(self, rows):
        """Saves (slo, minute, good, total) rows, all or none. A minute sent again is replaced."""
        rows = list(rows)
        for name, minute, good, total in rows:
            if not 0 <= good <= total:
                raise ValueError(f"{name} at {minute}: {good} good of {total}")
        with self.db:
            self.db.executemany(
                "INSERT INTO counts VALUES (?, ?, ?, ?) ON CONFLICT DO UPDATE SET good = excluded.good, total = excluded.total",
                rows,
            )

    def window(self, slo, end, minutes):
        """(good, total) of the last minutes: events, or slices of one minute."""
        if slo.kind == "slices":
            counts = "sum(good * 100.0 >= total * :limit), count(*)"
        else:
            counts = "sum(good), sum(total)"
        values = {"slo": slo.name, "start": end - minutes, "end": end, "limit": slo.slice_good}
        good, total = self.db.execute(f"SELECT {counts} {IN_WINDOW}", values).fetchone()
        return good or 0, total or 0

    def latest(self, name):
        """The last minute with data, or None."""
        return self.db.execute("SELECT max(minute) FROM counts WHERE slo = ?", [name]).fetchone()[0]


MINUTES_PER_DAY = 1440
# (long window, short window, share of the budget spent in the long one, action)
POLICY = [(60, 5, 0.02, "page"), (360, 30, 0.05, "page"), (4320, 360, 0.10, "ticket")]


def burn_rate(slo, store, end, minutes):
    """How many times faster than allowed the budget was spent, or None without events."""
    good, total = store.window(slo, end, minutes)
    return (total - good) / total / slo.allowed if total else None


def alerts(slo, store, now):
    """The alerts of an objective that hold now, the most urgent first."""
    found = []
    for long, short, share, action in POLICY:
        limit = share * slo.window_days * MINUTES_PER_DAY / long
        slow, fast = burn_rate(slo, store, now, long), burn_rate(slo, store, now, short)
        if slow is None or fast is None or slow <= limit or fast <= limit:
            continue
        good, total = store.window(slo, now, long)
        if total - good < slo.min_bad:
            continue
        found.append(
            {
                "slo": slo.name,
                "action": action,
                "owner": slo.owner,
                "window": long,
                "burn_rate": round(slow, 2),
                "limit": round(limit, 2),
            }
        )
    return found


LONGEST_EXCLUSION = 1440
CAREFUL = 0.25
DAYS_FOR_FORECAST = 3


def exclude(store, name, first, last, by, reason):
    """Takes the minutes after `first` up to `last` out of an objective, on the record."""
    if not by.strip() or not reason.strip():
        raise ValueError("an exclusion needs an author and a reason")
    if not 0 < last - first <= LONGEST_EXCLUSION:
        raise ValueError(f"an exclusion lasts from 1 to {LONGEST_EXCLUSION} minutes")
    with store.db:
        insert = "INSERT INTO exclusions (slo, first, last, by, reason) VALUES (?, ?, ?, ?, ?)"
        return store.db.execute(insert, [name, first, last, by, reason]).lastrowid


def exclusions(store, name, end, minutes):
    """The exclusions that touch a window, oldest first."""
    rows = store.db.execute(
        "SELECT id, first, last, by, reason FROM exclusions"
        " WHERE slo = ? AND last > ? AND first < ? ORDER BY first, id",
        [name, end - minutes, end],
    )
    return [dict(zip(("id", "first", "last", "by", "reason"), row, strict=True)) for row in rows]


def budget(slo, store, now):
    """The state of the error budget at the end of a window, and what to do about it."""
    window = slo.window_days * MINUTES_PER_DAY
    good, total = store.window(slo, now, window)
    bad = total - good
    spent = bad / (total * slo.allowed) if total else 0.0
    remaining = 1 - spent
    days_left = None
    pace = burn_rate(slo, store, now, DAYS_FOR_FORECAST * MINUTES_PER_DAY)
    if remaining <= 0:
        days_left = 0.0
    elif pace and pace > 1:
        days_left = round(remaining * slo.window_days / pace, 1)
    if remaining <= 0:
        decision = "freeze"
    elif remaining < CAREFUL or days_left is not None:
        decision = "careful"
    else:
        decision = "ship"
    return {
        "slo": slo.name,
        "sli": round(good / total * 100, 4) if total else None,
        "good": good,
        "total": total,
        "bad": bad,
        "remaining": round(remaining, 4),
        "days_left": days_left,
        "decision": decision if total else "no data",
    }


CODES = {"ship": 0, "careful": 0, "freeze": 1, "no data": 2}


def rows_of(path, slos):
    """The rows of a CSV file, checked against the specification."""
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["slo", "minute", "good", "total"]:
            raise ValueError(f"{path}: the header must be slo,minute,good,total")
        for row in reader:
            where = f"{path}:{reader.line_num}"
            if row["slo"] not in slos:
                raise ValueError(f"{where}: unknown slo {row['slo']}")
            try:
                numbers = [int(row[key]) for key in ("minute", "good", "total")]
            except (TypeError, ValueError):
                raise ValueError(f"{where}: minute, good and total must be whole numbers") from None
            yield row["slo"], *numbers


def percent(share):
    return f"{share * 100:.1f}%"


def escape(text):
    """Text that cannot break a Markdown table."""
    return " ".join(text.split()).replace("|", "\\|")


def report(slos, store, now):
    """A Markdown report for a review, the objective with the least budget first."""
    states = [(budget(slo, store, now), slo) for slo in slos]
    states.sort(key=lambda pair: (pair[0]["remaining"], pair[0]["slo"]))
    lines = [
        "# Service level objectives",
        "",
        "| SLO | Service | Objective | Measured | Budget left | Runs out in | Decision |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    notes = []
    for state, slo in states:
        measured = "-" if state["sli"] is None else f"{state['sli']:.2f}%"
        left = percent(state["remaining"]) if state["total"] else "-"
        ends = "-" if state["days_left"] is None else f"{state['days_left']:.1f} days"
        cells = [slo.name, escape(slo.service), f"{slo.objective}%", measured, left, ends, state["decision"]]
        lines.append(f"| {' | '.join(cells)} |")
        for item in exclusions(store, slo.name, now, slo.window_days * MINUTES_PER_DAY):
            time = f"{item['last'] - item['first']} minutes"
            notes.append(f"- {slo.name}: {time}, by {escape(item['by'])}: {escape(item['reason'])}")
    if notes:
        lines += ["", "## Excluded time", "", *notes]
    return "\n".join(lines)


def run(options, slos, store):
    if options.command == "ingest":
        rows = [row for path in options.files for row in rows_of(path, slos)]
        store.add(rows)
        print(f"{len(rows)} rows")
        return 0
    if options.command == "exclude":
        chosen = choose(slos, options.slo)
        number = exclude(store, chosen.name, options.first, options.last, options.by, options.reason)
        print(f"exclusion {number}")
        return 0
    now = options.now
    if now is None:
        now = max((store.latest(name) or 0 for name in slos), default=0)
    if options.command == "alerts":
        found = [alert for slo in slos.values() for alert in alerts(slo, store, now)]
        for alert in found:
            print(json.dumps(alert))
        return 1 if found else 0
    if options.command == "report":
        print(report(slos.values(), store, now))
        return 0
    state = budget(choose(slos, options.slo), store, now)
    print(f"{state['slo']}: {state['decision']}, {percent(state['remaining'])} of the budget left")
    if state["decision"] == "freeze" and options.override:
        print(f"gate: overridden: {options.override}", file=sys.stderr)
        return 0
    return CODES[state["decision"]]


def choose(slos, name):
    if name not in slos:
        raise ValueError(f"unknown slo {name}")
    return slos[name]


def reason(text):
    if not text.strip():
        raise argparse.ArgumentTypeError("a reason is needed")
    return text


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="slo", description="Objectives, budgets and decisions.")
    parser.add_argument("--spec", default="slo.toml")
    parser.add_argument("--db", default="slo.db")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ingest", help="read CSV files").add_argument("files", nargs="+")
    leave_out = commands.add_parser("exclude", help="take minutes out, on the record")
    leave_out.add_argument("slo")
    leave_out.add_argument("first", type=int)
    leave_out.add_argument("last", type=int)
    leave_out.add_argument("--by", required=True)
    leave_out.add_argument("--reason", required=True)
    gate = commands.add_parser("gate", help="may we release?")
    gate.add_argument("slo")
    gate.add_argument("--override", type=reason, metavar="REASON")
    for command in (gate, commands.add_parser("alerts"), commands.add_parser("report")):
        command.add_argument("--now", type=int, help="the minute; by default the last with data")
    options = parser.parse_args(arguments)
    try:
        slos = load_spec(Path(options.spec).read_text(encoding="utf-8"))
        with contextlib.closing(Store(options.db)) as store:
            return run(options, slos, store)
    except (OSError, ValueError, sqlite3.Error) as error:
        for line in getattr(error, "errors", [error]):
            print(f"slo: {line}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
