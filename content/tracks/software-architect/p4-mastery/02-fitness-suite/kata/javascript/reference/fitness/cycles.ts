type Folders = ReadonlyMap<string, ReadonlySet<string>>;

/** The groups of two or more folders that all reach each other, sorted. */
export function findCycles(folders: Folders): string[][] {
  const reach = new Map([...folders.keys()].map((folder) => [folder, reachable(folders, folder)]));
  const cycles: string[][] = [];
  const grouped = new Set<string>();
  for (const folder of [...folders.keys()].sort()) {
    if (grouped.has(folder)) continue;
    const others = [...(reach.get(folder) ?? [])].filter((other) => other !== folder && reach.get(other)?.has(folder));
    if (others.length > 0) cycles.push([folder, ...others].sort());
    for (const other of others) grouped.add(other);
  }
  return cycles;
}

function reachable(folders: Folders, start: string): Set<string> {
  const seen = new Set<string>();
  const todo = [start];
  for (let next = todo.pop(); next !== undefined; next = todo.pop()) {
    for (const used of folders.get(next) ?? []) {
      if (!seen.has(used)) todo.push(used);
      seen.add(used);
    }
  }
  return seen;
}
