# Napkin Math

`latency.py` already has `LATENCY_NS`, the latency table of the lesson with one round number
per row, in nanoseconds. Implement three functions. A **plan** is a list of
`(operation, count)` pairs, such as `[("dc_round_trip", 200), ("ram", 5_000)]`; the same
operation may appear more than once.

## `cost_ns(plan) -> float`

The sum of `count * LATENCY_NS[operation]`. An operation that is not in the table or a negative
count raises `ValueError`. An empty plan costs 0.

## `human(ns) -> str`

The duration with three significant digits in the largest unit that keeps it under 1000:
`ns`, `µs`, `ms` or `s` (seconds have no upper limit). Round first, then choose the unit, and
drop trailing zeros:

| `ns` | Result |
| ---: | :--- |
| `0.3` | `0.3 ns` |
| `15` | `15 ns` |
| `1500` | `1.5 µs` |
| `123456` | `123 µs` |
| `999700` | `1 ms` |
| `2_000_000` | `2 ms` |
| `1_234_567_890` | `1.23 s` |
| `0` | `0 ns` |

A negative duration raises `ValueError`.

## `bottleneck(plan) -> tuple[str, float]`

The operation that costs the most in the plan (adding up its repeats) and its share of the
total, between 0 and 1. On a tie, the operation that appears first in the plan wins. An empty
plan, or one that costs nothing, raises `ValueError`.

## Try it

When the tests pass, compare in a Python shell a page that runs 200 queries in a data centre
with one that runs a single query and reads 200 rows from RAM. Which step dominates each plan,
and by how many orders of magnitude do they differ?
