import type { ImportGraph } from "./importGraph.ts";

/** The boundary rule of a modular monolith, over the graph that `scan` returns. */

/** Every use that crosses a module boundary other than through an api, sorted. */
export function violations(graph: ImportGraph, root: string, modules: readonly string[]): string[] {
  throw new Error("todo write the module boundary rule");
}
