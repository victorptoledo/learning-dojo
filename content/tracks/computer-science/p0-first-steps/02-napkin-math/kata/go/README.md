# Napkin Math (Go)

`latency.go` already has `NS`, the latency table of the lesson with one round number per row,
in nanoseconds. Implement three functions. A **plan** is a slice of `Step` values, such as
`[]Step{{"dc_round_trip", 200}, {"ram", 5_000}}`; the same operation may appear in more than
one step.

## `Cost(plan []Step) (float64, error)`

The sum of `count * NS[operation]`. An operation that is not in the table or a negative count
returns an error. An empty plan costs 0.

## `Human(ns float64) (string, error)`

The duration with three significant digits in the largest unit that keeps it under 1000: `ns`,
`µs`, `ms` or `s` (seconds have no upper limit). Round first, then choose the unit, and drop
trailing zeros:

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

A negative duration returns an error.

## `Bottleneck(plan []Step) (operation string, share float64, err error)`

The operation that costs the most in the plan (adding up its repeats) and its share of the
total, between 0 and 1. On a tie, the operation that appears first in the plan wins. An empty
plan, or one that costs nothing, returns an error.

## Try it

When the tests pass, compare in a small `main` or an example test a page that runs 200 queries
in a data centre with one that runs a single query and reads 200 rows from RAM. Which step
dominates each plan, and by how many orders of magnitude do they differ?
