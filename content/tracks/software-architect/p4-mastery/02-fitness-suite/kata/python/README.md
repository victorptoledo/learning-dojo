# A Fitness Function Suite (Python)

Everything works on the graph that `import_graph.scan(root)` returns (module → modules it
imports) and on `abstract_modules(root)` (the modules that define only interfaces). Only
**scanned** modules count: the standard library, other packages and the extra name `ambient`
never do.

## Part 1: package metrics

`measure(graph, abstract)` in `fitness/metrics.py` returns, for every package that holds a
scanned module, a
`PackageMetrics(package, afferent, efferent, instability, abstractness, distance)`:

| Metric | Definition |
| --- | --- |
| afferent coupling `Ca` | the number of scanned modules **outside** the package that import at least one module inside it |
| efferent coupling `Ce` | the number of scanned modules outside the package that modules inside it import |
| instability `I` | `Ce / (Ca + Ce)`, and `0` when both are `0` |
| abstractness `A` | abstract modules in the package / modules in the package |
| distance `D` | `abs(A + I - 1)`: how far the package is from the main sequence |

The result is a `dict` keyed by package name, in sorted order.

## Part 2: cycles

`find_cycles(packages)` in `fitness/cycles.py` takes the graph of `package_dependencies` and
returns every package cycle as a list of package names: each group of two or more that all
reach each other (a strongly connected component). Names inside a group are sorted, and the
groups are sorted by their first name. No cycle: an empty list.

## Part 3: the ratchet

A legacy codebase breaks rules today. Failing the build on all of them stops the team; ignoring
them lets them grow. `ratchet(baseline, current)` in `fitness/ratchet.py` returns
`RatchetResult(new_violations, fixed)`, two sorted lists. The new violations are in `current`
but not in the baseline (the build fails, `passes` is false); the fixed ones are in the
baseline but no longer in `current` (the build passes, and you should remove them from the
baseline so they cannot come back).

## Part 4: the suite

`violations(graph, abstract)` in `fitness/suite.py` returns, sorted:

- `"cycle: <first>, <second>, ..."` for each cycle from Part 2;
- `"main sequence: <package> D=<distance>"` for each package with `D > 0.7`, the distance with
  two decimals (`f"{distance:.2f}"`).

`tests/test_suite.py` runs the suite on the small app in `app` and ratchets it against
`fitness-baseline.txt`, one violation per line. The baseline is given and matches the app as it
is.

## What the grading tests check

- The metrics, the cycles, the ratchet and the suite on small graphs, including library modules
  that must be ignored, packages with no dependencies, self-contained cycles and two separate
  cycles.
- The suite on the real app, read from its source files.
