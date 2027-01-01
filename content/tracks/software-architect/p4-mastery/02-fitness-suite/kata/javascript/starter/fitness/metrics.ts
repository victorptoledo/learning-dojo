import type { FolderMetrics } from "./folderMetrics.ts";
import type { ImportGraph } from "./importGraph.ts";

/** Robert C. Martin's metrics for every folder that holds a scanned file, sorted by folder. */
export function measure(graph: ImportGraph, abstract: ReadonlySet<string>): Map<string, FolderMetrics> {
  throw new Error("todo measure every folder");
}
