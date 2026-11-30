# Sidequest: Dependency analyzer

"Billing is too coupled" starts an argument; "billing has an instability of 0.33 and is in a
cycle with orders" starts a fix. You build the analyzer behind such sentences, from an empty
folder, in three stages:

1. **Metrics:** read the modules and their dependencies, and compute Robert C. Martin's
   component metrics for each module.
2. **Cycles and stability:** find every package cycle (the Acyclic Dependencies Principle)
   and every dependency on a less stable module (the Stable Dependencies Principle).
3. **Layers:** declare layers and report the dependencies that break them, relaxed or
   strict.

How it is checked:

- The contract is `Architecture.parse(text)`, its methods and the `ModuleMetrics` and
  `ArchitectureException` types the starter declares. Plain Java 25, no framework.
- The numbers, the problem texts and the order of every list are the contract; each stage
  gives them exactly.

When you are done, `[A]` copies a review prompt: ask an AI where Martin's metrics mislead,
and what a fitness function in your build would check instead.
