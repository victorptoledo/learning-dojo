import type { FolderMetrics } from "./folderMetrics.ts";
import { type ImportGraph, folderOf } from "./importGraph.ts";

/** Robert C. Martin's metrics for every folder that holds a scanned file, sorted by folder. */
export function measure(graph: ImportGraph, abstract: ReadonlySet<string>): Map<string, FolderMetrics> {
  const folders = [...new Set([...graph.keys()].map(folderOf))].sort();
  return new Map(folders.map((folder) => [folder, measureFolder(folder, graph, abstract)]));
}

function measureFolder(folder: string, graph: ImportGraph, abstract: ReadonlySet<string>): FolderMetrics {
  const isInside = (file: string) => graph.has(file) && folderOf(file) === folder;
  const isOutside = (file: string) => graph.has(file) && folderOf(file) !== folder;
  const files = [...graph.keys()].filter(isInside);
  const used = new Set(files.flatMap((file) => [...(graph.get(file) ?? [])]).filter(isOutside));
  const users = [...graph].filter(([file, imports]) => isOutside(file) && [...imports].some(isInside));
  const [afferent, efferent] = [users.length, used.size];
  const instability = efferent === 0 ? 0 : efferent / (afferent + efferent);
  const abstractness = files.filter((file) => abstract.has(file)).length / files.length;
  const distance = Math.abs(abstractness + instability - 1);
  return { folder, afferent, efferent, instability, abstractness, distance };
}
