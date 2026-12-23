# What Do the Bad Ones Share?

Write `compare.py`. An event is a dict from field names to values (text, numbers, booleans or `None`).

## `label(value, bounds)`

How a value appears in a comparison. Without `bounds` (`None`), it is the value itself. With `bounds`, an increasing list of
numbers, a number becomes a text: `"<10"` below the first bound, `"10-50"` from a bound up to but not including the next, and
`">=50"` from the last bound on. `None` stays `None`. Bounds are printed as they were given.

## `compare(events, is_bad, bounds=None, ignore=(), min_bad=5)`

Splits the events with `is_bad(event)`, and returns a list of `Finding(key, value, bad_share, good_share, bad_count)`, given in
the starter. `finding.difference` is `bad_share - good_share`.

- Every pair of field and value found **among the bad events** is a candidate. A field that an event lacks counts as
  `None`: "has no `coupon`" can be the answer.
- `bounds` is a dict from field to list, for the fields to put in buckets.
- Leave out: the fields in `ignore`; pairs in fewer than `min_bad` bad events; differences of 0 or less; and
  **identifiers**, that is, fields without bounds where more than half of **all** events have a value of their own (count the
  distinct values, `None` included, and compare with the number of events).
- Order: the largest difference first, then the field name, then `str(value)`. Differences are equal when they are the same after
  rounding to 9 decimals.
- With no bad events, or no good ones, there is nothing to compare: return `[]`.

## `explain(events, is_bad, **options)`

Finds causes, one at a time, for the case in which one attribute drags others along. Options are those of `compare`.

1. Compare. If the best finding has a difference below `0.2`, stop.
2. Keep it, and remove **all** events with that value (bad and good), as if that problem had been fixed.
3. Repeat with what is left.

It returns the list of findings, in the order in which they were found. An attribute that only looked guilty because it travels
with another one disappears in the second round.

Run the visible tests with `uv run pytest`; hidden tests and ruff run when you save.
