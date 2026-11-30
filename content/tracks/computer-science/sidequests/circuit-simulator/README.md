# Sidequest: Circuit simulator

Every adder in a CPU is a few gates wired together. You build the tool hardware designers
start with: a simulator for combinational circuits written as a text netlist, in three
stages:

1. **Parse and evaluate:** gates in any order, every mistake reported at once, cycles found
   and named, and a full adder that adds.
2. **Equivalence:** truth tables, a check that finds the first input where two circuits
   disagree, and a converter that rebuilds any circuit from NAND gates alone.
3. **Timing:** the depth of every signal and the critical path, which shows why a
   ripple-carry adder gets slower with every bit.

How it is checked:

- The entry point is `circuit.py`: `parse(text)`, `Circuit` and `CircuitError`. The contract
  tests parse netlists, evaluate them on every input combination and compare problem texts.
- Use the standard library only. `tests/` is yours too: add your own pytest tests there.

When you are done, `[A]` copies a review prompt: ask an AI what a sequential circuit (a
flip-flop with a clock) would need from your simulator.
