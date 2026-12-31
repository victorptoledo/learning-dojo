# Only NAND

Practice for *Checkpoint 1*. A `nand` gate gives `0` only when both inputs are `1`. You can build every circuit of a computer from it. Prove it in `gates.py`. A bit is the `int` `0` or `1`, and a number is a list of bits with the **least significant bit first**: `[0, 1, 1]` is 6.

1. `not_(a)`, `and_(a, b)`, `or_(a, b)`, `xor(a, b)`: each one only calls `nand` or a gate that you already have. `xor` is possible with **four** `nand`s.
2. `full_adder(a, b, carry)` returns `(sum, carry)`.
3. `add(a, b, carry=0)` adds two lists of the same length and returns `(bits, carry)`: a *ripple-carry adder*, one full adder after the other.
4. `subtract(a, b)` returns `(bits, borrow)`. Do not build a new circuit: in two's complement `a - b` is `a + not b + 1`, and `add` already has a carry that can be 1. `borrow` is `1` when `b` is larger than `a` (without signs).
5. `mux(choice, a, b)` returns the bit `a` when `choice` is `0`, and `b` when it is `1`.

Outside `nand` there is no `if`, no `+ - * %`, no `== <`, no `and or not` and none of `& | ^ ~`. A `for` loop is fine: it stands for wires, not for decisions. The tests read your code to check that, and they count how often `nand` is called: a full adder may use at most **13**.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
