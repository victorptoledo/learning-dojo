import { type ImportGraph } from "./importGraph.ts";

/** The dependency rule of a hexagon, as code over the graph that `scan` returns. */

/** Every forbidden use under `root`, as sorted "from -> to" lines. */
export function violations(graph: ImportGraph, root: string): string[] {
  throw new Error("todo write the three rules");
}
