"""The error budget office: reference for stage 4. See the stage README."""

import re
import sqlite3
import tomllib
from dataclasses import dataclass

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
