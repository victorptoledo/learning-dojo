# Sidequest: Theory lab

The Advanced phase is theory: what a finite automaton can recognise, what no program can
decide, why some problems seem to need exponential time, and why concurrent code fails only
sometimes. Here each idea becomes a small tool in `theory.py`, in four stages:

1. **Automata:** DFAs that accept words, combine by product (and, or, difference), answer
   emptiness and equivalence, and minimise.
2. **Turing:** a simulator for Turing machines written as rule text, with a step limit
   because halting cannot be decided, and a binary increment machine of your own.
3. **SAT:** read DIMACS, check a certificate in linear time, solve with DPLL, and reduce
   graph colouring to SAT.
4. **Interleavings:** a model checker that runs every interleaving of small threads to find
   lost updates, deadlocks and broken mutual exclusion, with the shortest trace.

How it is checked: pytest imports `theory` and calls what each stage README names; `ruff`
checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask an AI why your model checker's state
count explodes with a third Peterson thread, and what real model checkers do about it.
