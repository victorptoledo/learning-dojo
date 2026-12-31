# A Fitness Function Suite (C#)

Everything works on the graph that `ClassGraph.Scan(root)` returns (type → types it uses) and
on `ClassGraph.AbstractTypes(root)` (the interfaces and abstract classes). Only **scanned**
types count: .NET, libraries and the extra name `ambient` never do.

## Part 1: namespace metrics

`Metrics.Of(graph, abstractTypes)` returns, for every namespace that holds a scanned type, a
`NamespaceMetrics(Namespace, Afferent, Efferent, Instability, Abstractness, Distance)`:

| Metric | Definition |
| --- | --- |
| afferent coupling `Ca` | the number of scanned types **outside** the namespace that use at least one type inside it |
| efferent coupling `Ce` | the number of scanned types outside the namespace that types inside it use |
| instability `I` | `Ce / (Ca + Ce)`, and `0` when both are `0` |
| abstractness `A` | abstract types in the namespace / types in the namespace |
| distance `D` | `Math.Abs(A + I - 1)`: how far the namespace is from the main sequence |

The result is a dictionary keyed by namespace, in ordinal order.

## Part 2: cycles

`Cycles.Find(namespaces)` takes the graph of `ClassGraph.NamespaceDependencies` and returns
every namespace cycle as a list of namespaces: each group of two or more that all reach each
other (a strongly connected component). Names inside a group are sorted, and the groups are
sorted by their first name. No cycle: an empty list.

## Part 3: the ratchet

A legacy codebase breaks rules today. Failing the build on all of them stops the team; ignoring
them lets them grow. `Ratchet.Check(baseline, current)` returns
`RatchetResult(NewViolations, Fixed)`, two sorted lists (ordinal). The new violations are in
`current` but not in the baseline (the build fails, `Passes` is false); the fixed ones are in
the baseline but no longer in `current` (the build passes, and you should remove them from the
baseline so they cannot come back).

## Part 4: the suite

`FitnessSuite.Violations(graph, abstractTypes)` returns, sorted:

- `"cycle: <first>, <second>, ..."` for each cycle from Part 2;
- `"main sequence: <namespace> D=<distance>"` for each namespace with `D > 0.7`, the distance
  with two decimals and a point in every culture (`FormattableString.Invariant`).

`SuiteTest` runs the suite on the small app in `Dojo.App` and ratchets it against
`fitness-baseline.txt`, one violation per line. The baseline is given and matches the app as it
is.

## What the grading tests check

- The metrics, the cycles, the ratchet and the suite on small graphs, including .NET types that
  must be ignored, namespaces with no dependencies, self-contained cycles and two separate
  cycles.
- The suite on the real app, read from its compiled types.
