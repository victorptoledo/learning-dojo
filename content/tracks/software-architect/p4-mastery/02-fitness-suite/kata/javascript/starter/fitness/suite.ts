import type { ImportGraph } from "./importGraph.ts";

/** The suite the build runs: folder cycles, and folders far from the main sequence, sorted. */
export function violations(graph: ImportGraph, abstract: ReadonlySet<string>): string[] {
  throw new Error("todo run every fitness function");
}
