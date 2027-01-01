import { findCycles } from "./cycles.ts";
import { type ImportGraph, folderDependencies } from "./importGraph.ts";
import { measure } from "./metrics.ts";

/** The suite the build runs: folder cycles, and folders far from the main sequence, sorted. */
export function violations(graph: ImportGraph, abstract: ReadonlySet<string>): string[] {
  const cycles = findCycles(folderDependencies(graph)).map((cycle) => `cycle: ${cycle.join(", ")}`);
  const far = [...measure(graph, abstract).values()]
    .filter(({ distance }) => distance > 0.7)
    .map(({ folder, distance }) => `main sequence: ${folder} D=${distance.toFixed(2)}`);
  return [...cycles, ...far].sort();
}
