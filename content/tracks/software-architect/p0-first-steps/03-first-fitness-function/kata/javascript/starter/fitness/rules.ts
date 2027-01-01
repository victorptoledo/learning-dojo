import type { ImportGraph } from "./importGraph.ts";

/** Architectural rules written as code, over the graph that `scan` returns. */

/**
 * The imports that break "`fromFolder` uses nothing in the `forbiddenFolders`", as
 * "from -> to" lines, sorted and without duplicates.
 */
export function violations(
  graph: ImportGraph,
  fromFolder: string,
  forbiddenFolders: readonly string[],
): string[] {
  throw new Error("todo list the forbidden imports");
}
