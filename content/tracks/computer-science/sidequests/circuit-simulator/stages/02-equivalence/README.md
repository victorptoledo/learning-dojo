Two circuits that look nothing alike can compute the same function, and one gate is enough
to build them all. Add three methods to `Circuit`.

| Method | Returns |
|---|---|
| `truth_table()` | a list of `(input_bits, output_bits)` tuples, one per input combination, inputs in `inputs` order, combinations in counting order (`(0, 0)`, `(0, 1)`, `(1, 0)`, `(1, 1)` for two inputs), outputs in `outputs` order |
| `equivalent(other)` | `None` when both circuits give the same outputs for every input combination, otherwise the **first** combination (in counting order of `self.inputs`) where they differ, as a dict input to bit. Circuits whose input or output names differ (as sets) raise `CircuitError(["the circuits have different inputs or outputs"])`; the order of the names may differ |
| `to_nand()` | a new `Circuit`, equivalent to this one, with the same inputs and outputs and **only `NAND` gates** |

`to_nand` is the proof that NAND is universal: `NOT x` is `NAND x x`, `AND` is a NAND followed
by a NOT, `OR` is a NAND of the inverted inputs, and `XOR` of two is four NANDs. The new
circuit may add signals of its own, but their names must not clash with any name of the
original, and every original output must still be a signal of the new circuit.

> [!TIP]
> `itertools.product((0, 1), repeat=n)` lists the combinations in counting order. Build the
> NAND circuit gate by gate in the order `evaluate` already uses.
