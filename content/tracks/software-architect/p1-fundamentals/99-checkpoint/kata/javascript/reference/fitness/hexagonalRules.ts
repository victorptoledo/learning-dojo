import { type ImportGraph, folderOf } from "./importGraph.ts";

/** The dependency rule of a hexagon, as code over the graph that `scan` returns. */

/** Every forbidden use under `root`, as sorted "from -> to" lines. */
export function violations(graph: ImportGraph, root: string): string[] {
  const isIn = (file: string, folder: string): boolean => file.startsWith(`${root}/${folder}/`);
  const isOuter = (file: string): boolean => isIn(file, "adapters") || folderOf(file) === root;
  const isForbidden = (file: string, used: string): boolean => {
    const inDomain = isIn(file, "domain");
    if (!inDomain && !isIn(file, "application")) return false;
    return used === "ambient" || isOuter(used) || (inDomain && isIn(used, "application"));
  };
  return [...graph]
    .flatMap(([file, uses]) => [...uses].filter((used) => isForbidden(file, used)).map((used) => `${file} -> ${used}`))
    .sort();
}
