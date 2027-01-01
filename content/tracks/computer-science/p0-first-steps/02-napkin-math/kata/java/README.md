# Napkin Math (Java)

`Operation.java` already has the latency table of the lesson, one constant per row with one
round number in nanoseconds. Implement three static methods in `Latency.java`. A **plan** is a
`List<Step>`, and a `Step` is an operation and a count, such as `new Step(DC_ROUND_TRIP, 200)`;
the same operation may appear in more than one step.

## `double costNs(List<Step> plan)`

The sum of the count times the latency of every step. A `Step` with a negative count cannot be
created: its constructor, which you also write, throws `IllegalArgumentException`. An empty
plan costs 0.

## `String human(double ns)`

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

A negative duration throws `IllegalArgumentException`. The text must not depend on the language
of the computer.

## `Bottleneck bottleneck(List<Step> plan)`

The operation that costs the most in the plan (adding up its repeats) and its share of the
total, between 0 and 1. On a tie, the operation that appears first in the plan wins. An empty
plan, or one that costs nothing, throws `IllegalArgumentException`.

## Try it

When the tests pass, compare in `jshell` or in a small `main` a page that runs 200 queries in a
data centre with one that runs a single query and reads 200 rows from RAM. Which step dominates
each plan, and by how many orders of magnitude do they differ?
