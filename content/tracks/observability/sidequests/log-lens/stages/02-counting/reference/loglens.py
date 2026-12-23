"""A lens for logs: reference for stage 2. See the stage README."""

import json
import math
import operator
import re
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
