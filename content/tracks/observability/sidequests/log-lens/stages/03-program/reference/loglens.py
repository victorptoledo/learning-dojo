"""A lens for logs: reference for stage 3. See the stage README."""

import argparse
import gzip
import itertools
import json
import math
import operator
import re
import sys
from collections import Counter
from datetime import UTC, datetime

LEVELS = ["debug", "info", "warn", "error", "fatal"]
COMPARE = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le}
TERM = re.compile(r'(-?)(?:([\w.]+)(!=|>=|<=|=|>|<|~))?("[^"]*"|[^\s"]*)(?=\s|$)')


class QueryError(ValueError):
    """The query cannot be understood."""


def parse_line(line):
    """The record in a line, or None when the line is not a JSON object."""
    try:
        record = json.loads(line)
    except ValueError:
        return None
    return record if isinstance(record, dict) else None


def field(record, path):
    """The value of a field such as `http.status`, or None."""
    if path in record:
        return record[path]
    value = record
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def text(value):
    """A value as it is written in a query."""
    return value if isinstance(value, str) else json.dumps(value)


def rank(path, value):
    """A number to compare: the value itself, or the severity of a level."""
    if path == "level" and isinstance(value, str) and value.lower() in LEVELS:
        return LEVELS.index(value.lower())
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return value


def number(path, value):
    if path == "level" and value.lower() in LEVELS:
        return LEVELS.index(value.lower())
    try:
        return float(value)
    except ValueError:
        raise QueryError(f"{path}: {value!r} cannot be compared") from None


def term(path, sign, value):
    """The test of one term of the query, without its minus."""
    if path is None:
        return lambda record: value.lower() in text(field(record, "msg") or "").lower()
    if sign == "~":
        return lambda record: (
            field(record, path) is not None and value.lower() in text(field(record, path)).lower()
        )
    if sign == "=":
        return lambda record: field(record, path) is not None and text(field(record, path)) == value
    if sign == "!=":
        return lambda record: field(record, path) is None or text(field(record, path)) != value
    limit, compare = number(path, value), COMPARE[sign]

    def compared(record):
        found = rank(path, field(record, path))
        return found is not None and compare(found, limit)

    return compared


def compile_query(query):
    """A function that says whether a record matches every term of the query."""
    tests, position, query = [], 0, query.strip()
    while position < len(query):
        match = TERM.match(query, position)
        if not match or match.end() == position:
            raise QueryError(f"cannot read the query at: {query[position:]}")
        minus, path, sign, value = match.groups()
        value = value.removeprefix('"').removesuffix('"')
        if path is None and not value:
            raise QueryError(f"empty term at: {query[position:]}")
        test = term(path, sign, value)
        tests.append((test, not minus))
        position = match.end()
        while position < len(query) and query[position].isspace():
            position += 1
    return lambda record: all(test(record) == wanted for test, wanted in tests)


def percentile(values, p):
    """The nearest-rank percentile of a list that is not empty."""
    return sorted(values)[max(1, math.ceil(p / 100 * len(values))) - 1]


def summarize(records, by, measure=None):
    """One row per value of `by`: count, and mean, p95 and max of `measure`."""
    groups = {}
    for record in records:
        value = field(record, by)
        groups.setdefault("(none)" if value is None else text(value), []).append(record)
    rows = []
    for name, members in groups.items():
        row = {"group": name, "count": len(members)}
        if measure:
            values = [rank("", field(member, measure)) for member in members]
            values = [value for value in values if value is not None]
            row["mean"] = round(sum(values) / len(values), 3) if values else None
            row["p95"] = percentile(values, 95) if values else None
            row["max"] = max(values, default=None)
        rows.append(row)
    return sorted(rows, key=lambda row: (-row["count"], row["group"]))


def moment(record):
    """The time of a record in seconds since 1970, or None."""
    try:
        when = datetime.fromisoformat(field(record, "ts"))
    except (TypeError, ValueError):
        return None
    return (when if when.tzinfo else when.replace(tzinfo=UTC)).timestamp()


def timeline(records, step):
    """(start of the interval, count) for every interval, also the empty ones."""
    counts = Counter()
    for record in records:
        when = moment(record)
        if when is not None:
            counts[int(when // step)] += 1
    if not counts:
        return []
    return [(slot * step, counts[slot]) for slot in range(min(counts), max(counts) + 1)]


def lines_of(name):
    """The lines of a file, of a .gz file or, for `-`, of standard input."""
    if name == "-":
        yield from sys.stdin
        return
    reader = gzip.open if name.endswith(".gz") else open
    with reader(name, "rt", encoding="utf-8", errors="replace") as file:
        yield from file


class Reader:
    """Reads records one at a time and counts the lines that are none."""

    def __init__(self, names):
        self.names = names
        self.skipped = 0

    def __iter__(self):
        for name in self.names:
            for line in lines_of(name):
                if not line.strip():
                    continue
                record = parse_line(line)
                if record is None:
                    self.skipped += 1
                else:
                    yield record


def show(record):
    """A record as one line for people."""
    rest = {key: value for key, value in record.items() if key not in ("ts", "level", "msg")}
    start = [text(record.get("ts", "-")), text(record.get("level", "-")).upper().ljust(5)]
    fields = [f"{key}={text(value)}" for key, value in rest.items()]
    return " ".join([*start, text(record.get("msg", "")), *fields]).rstrip()


def table(rows):
    """Rows as aligned columns, with a header."""
    heads = list(rows[0])
    cells = [heads] + [["-" if row[head] is None else str(row[head]) for head in heads] for row in rows]
    widths = [max(len(line[column]) for line in cells) for column in range(len(heads))]
    return "\n".join(
        "  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)).rstrip()
        for line in cells
    )


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="loglens", description="Search structured logs.")
    parser.add_argument("query")
    parser.add_argument("files", nargs="*", default=["-"])
    parser.add_argument("--by", help="count per value of this field")
    parser.add_argument("--measure", help="mean, p95 and max of this field, with --by")
    parser.add_argument("--top", type=int, help="show only the first rows or records")
    parser.add_argument("--json", action="store_true", help="one JSON object per line")
    options = parser.parse_args(arguments)
    if options.measure and not options.by:
        parser.error("--measure needs --by")

    reader = Reader(options.files or ["-"])
    try:
        matches = compile_query(options.query)
        found = (record for record in reader if matches(record))
        if options.by:
            found = summarize(found, options.by, options.measure)
        rows, printed = [], 0
        for item in itertools.islice(found, options.top):
            printed += 1
            if options.by and not options.json:
                rows.append(item)
            else:
                print(json.dumps(item) if options.json else show(item))
        if rows:
            print(table(rows))
    except (QueryError, OSError) as error:
        print(f"loglens: {error}", file=sys.stderr)
        return 2
    if reader.skipped:
        print(f"loglens: skipped {reader.skipped} lines that are not records", file=sys.stderr)
    return 0 if printed else 1


if __name__ == "__main__":
    sys.exit(main())
