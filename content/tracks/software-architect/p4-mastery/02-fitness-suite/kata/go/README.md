# A Fitness Function Suite (Go)

Go refuses to compile an import cycle between two packages, so here the unit is the
**component**: a folder directly under the root, with every package below it. A component can
still depend on another one that depends on it back, through different packages. Everything
works on the graph that `Scan(root)` returns (package → packages it imports) and on
`ScanTypes(root)` (how many types, and how many of them interfaces, each package declares).
Only **scanned** packages count: the standard library, modules and the extra name `ambient`
never do.

## Part 1: component metrics

`Measure(graph, types, root)` returns, for every component that holds a scanned package, a
`Metrics` with `Component`, `Afferent`, `Efferent`, `Instability`, `Abstractness` and
`Distance`:

| Metric | Definition |
| --- | --- |
| afferent coupling `Ca` | the number of scanned packages **outside** the component that import at least one package inside it |
| efferent coupling `Ce` | the number of scanned packages outside the component that packages inside it import |
| instability `I` | `Ce / (Ca + Ce)`, and `0` when both are `0` |
| abstractness `A` | interfaces in the component / types in the component, and `0` when it declares no type |
| distance `D` | `math.Abs(A + I - 1)`: how far the component is from the main sequence |

The result is a map keyed by component.

## Part 2: cycles

`FindCycles(components)` takes the graph of `Components` and returns every component cycle as a
slice of components: each group of two or more that all reach each other (a strongly connected
component). Names inside a group are sorted, and the groups are sorted by their first name. No
cycle: an empty slice.

## Part 3: the ratchet

A legacy codebase breaks rules today. Failing the build on all of them stops the team; ignoring
them lets them grow. `Ratchet(baseline, current)` returns a `RatchetResult` with two sorted
slices, `NewViolations` and `Fixed`. The new violations are in `current` but not in the
baseline (the build fails, `Passes()` is false); the fixed ones are in the baseline but no
longer in `current` (the build passes, and you should remove them from the baseline so they
cannot come back).

## Part 4: the suite

`Violations(graph, types, root)` returns, sorted:

- `"cycle: <first>, <second>, ..."` for each cycle from Part 2;
- `"main sequence: <component> D=<distance>"` for each component with `D > 0.7`, the distance
  with two decimals (`%.2f`).

`suite_test.go` runs the suite on the small app in `dojo/app` and ratchets it against
`fitness-baseline.txt`, one violation per line. The baseline is given and matches the app as it
is.

## What the grading tests check

- The metrics, the cycles, the ratchet and the suite on small graphs, including standard
  library packages that must be ignored, components with no dependencies, self-contained cycles
  and two separate cycles.
- The suite on the real app, read from its source files.
