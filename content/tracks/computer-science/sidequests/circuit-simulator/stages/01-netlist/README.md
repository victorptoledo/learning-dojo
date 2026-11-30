Write `circuit.py` with `parse(text) -> Circuit` and the `CircuitError` the starter
declares (its `.problems` is a list of strings).

## The netlist

```text
# a full adder
input a b cin
output sum cout
x1 = XOR a b
sum = XOR x1 cin
c1 = AND a b
c2 = AND x1 cin
cout = OR c1 c2
```

- `input` and `output` lines name signals (there may be several of each line; the order is
  the order of the names). Everything after `#` is a comment; blank lines are skipped.
- Every other line is `NAME = GATE SOURCE...`. Gates: `AND`, `OR`, `XOR`, `NAND`, `NOR` (two
  or more inputs; `XOR` of many is 1 when an odd number of them is 1) and `NOT` (exactly one).
- Gates may come in any order: `cout = OR c1 c2` may come before the lines of `c1` and `c2`.

## `parse` finds every problem at once

| Problem | When |
|---|---|
| `line N: expected 'NAME = GATE INPUTS...'` | a line of another shape |
| `line N: unknown gate 'X'` | |
| `line N: NOT takes 1 input`, `line N: AND takes 2 or more inputs` (with the gate's name) | wrong number of sources |
| `line N: 'X' is an input` | a gate drives an input |
| `line N: 'X' is already defined on line M` | two gates drive one signal |
| `line N: unknown signal 'X'` | a source that is neither an input nor a gate, after every line is read (in line order, then source order) |
| `output 'X' is never defined` | |
| `no input line`, `no output line` | |
| `cycle: a -> b -> a` | a gate depends on itself (only checked when the rest is valid; the path starts and ends at the same signal) |

The problems come in that order: every line problem, line by line, then the unknown
signals, the undefined outputs, the missing lines and, last, a cycle.

## `Circuit`

`inputs` and `outputs` (lists, in netlist order), `gates` (a dict from each driven signal to
its gate, which has `.kind`, the gate name, and `.inputs`, a tuple of its sources) and
`evaluate(values) -> dict`: `values` maps
every input to `0` or `1`, and the result maps every output to its bit, in output order.
Problems (`CircuitError`, all at once): `missing input 'X'` (input order), `unknown input 'X'`
(sorted), `input 'X' must be 0 or 1`.

> [!TIP]
> Order the gates once, when the netlist is parsed (a depth-first search that marks the
> signals it is inside of finds the cycles too), and `evaluate` becomes one loop.
