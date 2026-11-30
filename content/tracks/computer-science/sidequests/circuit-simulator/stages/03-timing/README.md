A circuit is only as fast as its longest chain of gates: that is why a 64-bit ripple-carry
adder is slow and real CPUs use carry-lookahead. Give every gate a delay of 1 and add:

| Method | Returns |
|---|---|
| `depth(signal=None)` | the delay of `signal`: `0` for an input, otherwise `1 +` the largest delay of its sources. Without a signal, the largest delay of any output (`0` when every output is an input) |
| `critical_path(signal)` | the slowest chain that ends at `signal`, from an input to `signal`, as a list of names: at each gate, step back to the source with the largest delay, the first such source in the gate's line when several tie |

Both raise `CircuitError(["unknown signal 'X'"])` for a name that is neither an input nor a
gate.

Use it on your own adders: chain full adders into a 4-bit ripple-carry adder and see the
carry's depth grow with every bit, while each sum bit stays shallow.

> [!TIP]
> The order `evaluate` uses works here too: walking it once fills every delay.
