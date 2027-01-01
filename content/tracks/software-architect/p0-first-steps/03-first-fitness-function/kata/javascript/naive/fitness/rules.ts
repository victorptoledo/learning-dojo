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
  return [...graph]
    .filter(([file]) => isIn(file, fromFolder))
    .flatMap(([file, uses]) =>
      [...uses]
        .filter((used) => forbiddenFolders.some((folder) => isIn(used, folder)))
        .map((used) => `${file} -> ${used}`),
    )
    .sort();
}

function isIn(file: string, folder: string): boolean {
  return file.startsWith(folder + "/");
}
