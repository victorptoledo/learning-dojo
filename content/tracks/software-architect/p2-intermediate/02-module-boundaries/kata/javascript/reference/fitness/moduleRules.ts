import type { ImportGraph } from "./importGraph.ts";

/** The boundary rule of a modular monolith, over the graph that `scan` returns. */

/** Every use that crosses a module boundary other than through an api, sorted. */
export function violations(graph: ImportGraph, root: string, modules: readonly string[]): string[] {
  const homes = modules.map((name) => `${root}/${name}/`);
  const homeOf = (file: string): string | undefined => homes.find((home) => file.startsWith(home));
  const isForbidden = (file: string, used: string): boolean => {
    const ours = homeOf(file);
    const theirs = homeOf(used);
    if (ours === undefined || theirs === undefined) return false;
    if (ours !== theirs) return !used.startsWith(`${theirs}api/`);
    return file.startsWith(`${ours}api/`) && used.startsWith(`${ours}internal/`);
  };
  return [...graph]
    .flatMap(([file, uses]) => [...uses].filter((used) => isForbidden(file, used)).map((used) => `${file} -> ${used}`))
    .sort();
}
