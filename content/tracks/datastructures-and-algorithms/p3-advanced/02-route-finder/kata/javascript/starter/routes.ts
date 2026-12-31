export type Edge = readonly [from: number, to: number, weight: number];

/** The fewest steps from S to E, or -1. */
export function gridDistance(grid: readonly string[]): number {
  throw new Error("todo grid distance");
}

/** The length of the shortest path from the source to every node, or -1. */
export function shortestDistances(n: number, edges: readonly Edge[], source: number): number[] {
  throw new Error("todo shortest distances");
}

/** The nodes of one shortest path, or an empty array. */
export function shortestPath(n: number, edges: readonly Edge[], source: number, target: number): number[] {
  throw new Error("todo shortest path");
}

/** The total weight of a minimum spanning tree, or -1. */
export function minimumSpanningTree(n: number, edges: readonly Edge[]): number {
  throw new Error("todo minimum spanning tree");
}
