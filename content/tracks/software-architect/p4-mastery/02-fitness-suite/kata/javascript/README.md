# A Fitness Function Suite (TypeScript)

Everything works on the graph that `scan(root)` in `fitness/importGraph.ts` returns (file →
files it imports) and on `abstractFiles(root)` (the files that export only types and
interfaces). Only **scanned** files count: `node:` modules, packages and the extra name
`ambient` never do.

## Part 1: folder metrics

`measure(graph, abstract)` in `fitness/metrics.ts` returns, for every folder that holds a
scanned file, a `FolderMetrics` with `folder`, `afferent`, `efferent`, `instability`,
`abstractness` and `distance`:

| Metric | Definition |
| --- | --- |
| afferent coupling `Ca` | the number of scanned files **outside** the folder that import at least one file inside it |
| efferent coupling `Ce` | the number of scanned files outside the folder that files inside it import |
| instability `I` | `Ce / (Ca + Ce)`, and `0` when both are `0` |
| abstractness `A` | abstract files in the folder / files in the folder |
| distance `D` | `Math.abs(A + I - 1)`: how far the folder is from the main sequence |

The result is a `Map` keyed by folder, in sorted order.

## Part 2: cycles

`findCycles(folders)` in `fitness/cycles.ts` takes the graph of `folderDependencies` and
returns every folder cycle as an array of folders: each group of two or more that all reach
each other (a strongly connected component). Names inside a group are sorted, and the groups
are sorted by their first name. No cycle: an empty array.

## Part 3: the ratchet

A legacy codebase breaks rules today. Failing the build on all of them stops the team; ignoring
them lets them grow. `ratchet(baseline, current)` in `fitness/ratchet.ts` returns a
`RatchetResult` with two sorted arrays, `newViolations` and `fixed`. The new violations are in
`current` but not in the baseline (the build fails); the fixed ones are in the baseline but no
longer in `current` (the build passes, and you should remove them from the baseline so they
cannot come back).

## Part 4: the suite

`violations(graph, abstract)` in `fitness/suite.ts` returns, sorted:

- `"cycle: <first>, <second>, ..."` for each cycle from Part 2;
- `"main sequence: <folder> D=<distance>"` for each folder with `D > 0.7`, the distance with
  two decimals (`distance.toFixed(2)`).

`tests/suite.test.ts` runs the suite on the small app in `app/` and ratchets it against
`fitness-baseline.txt`, one violation per line. The baseline is given and matches the app as it
is.

## What the grading tests check

- The metrics, the cycles, the ratchet and the suite on small graphs, including `node:` modules
  that must be ignored, folders with no dependencies, self-contained cycles and two separate
  cycles.
- The suite on the real app, read from its source files.
