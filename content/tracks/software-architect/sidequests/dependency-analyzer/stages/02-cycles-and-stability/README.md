Add two methods to `Architecture`.

## `cycles()`

Every group of two or more modules that can all reach each other through dependencies
(the strongly connected components), each group sorted by name, the groups sorted by their
first name. An acyclic graph returns an empty list. A cycle of five modules is one group of
five, not five pairs.

## `stableDependencyViolations()`

The Stable Dependencies Principle: depend in the direction of stability. For each dependency,
in the order of the description, when the target's instability (rounded, as in `metrics`) is
**greater** than the source's:

```text
hub (I=0.250) depends on less stable leafy (I=0.667)
```

with both values printed with 3 decimals. Equal instabilities are fine.

> [!TIP]
> Tarjan's algorithm finds every component in one depth-first pass; Kosaraju's needs two
> passes and the reversed graph. Either is fine at this size.
