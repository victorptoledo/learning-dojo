import { MinHeap } from "./minHeap.ts";
import { UnionFind } from "./unionFind.ts";

export type Edge = readonly [from: number, to: number, weight: number];

/** The fewest steps from S to E, or -1. */
export function gridDistance(grid: readonly string[]): number {
  const width = (grid[0]?.length ?? 0) + 1; // one more column, so the borders are easy to test
  const cells = grid.join("#");
  const start = cells.indexOf("S");
  const end = cells.indexOf("E");
  if (start < 0 || end < 0) {
    throw new RangeError("the grid needs an S and an E");
  }
  const seen = new Uint8Array(cells.length);
  seen[start] = 1;
  let level = [start];
  for (let steps = 0; level.length > 0; steps++) {
    const next: number[] = [];
    for (const cell of level) {
      if (cell === end) {
        return steps;
      }
      for (const neighbour of [cell + 1, cell - 1, cell + width, cell - width]) {
        if (seen[neighbour] === 0 && cells[neighbour] !== "#") { // outside, seen is undefined
          seen[neighbour] = 1;
          next.push(neighbour);
        }
      }
    }
    level = next;
  }
  return -1;
}

/** The length of the shortest path from the source to every node, or -1. */
export function shortestDistances(n: number, edges: readonly Edge[], source: number): number[] {
  return dijkstra(n, edges, source).distance.map((d) => (d === Infinity ? -1 : d));
}

/** The nodes of one shortest path, or an empty array. */
export function shortestPath(n: number, edges: readonly Edge[], source: number, target: number): number[] {
  const { distance, previous } = dijkstra(n, edges, source);
  if (distance[target] === Infinity) {
    return [];
  }
  const path = [target];
  for (let node = target; node !== source; ) {
    node = previous[node]!;
    path.push(node);
  }
  return path.reverse();
}

/** The total weight of a minimum spanning tree, or -1. */
export function minimumSpanningTree(n: number, edges: readonly Edge[]): number {
  checkWeights(edges);
  const sets = new UnionFind(n);
  let total = 0;
  for (const [a, b, weight] of edges.toSorted((x, y) => x[2] - y[2])) {
    if (sets.union(a, b)) {
      total += weight;
    }
  }
  return sets.components <= 1 ? total : -1;
}

function checkWeights(edges: readonly Edge[]): void {
  if (edges.some(([, , weight]) => weight < 0)) {
    throw new RangeError("a weight cannot be negative");
  }
}

function dijkstra(n: number, edges: readonly Edge[], source: number) {
  checkWeights(edges);
  const graph = Array.from({ length: n }, (): [to: number, weight: number][] => []);
  for (const [from, to, weight] of edges) {
    graph[from]!.push([to, weight]);
  }
  const distance = new Array<number>(n).fill(Infinity);
  const previous = new Array<number>(n).fill(-1);
  distance[source] = 0;
  const queue = new MinHeap<[distance: number, node: number]>((a, b) => a[0] - b[0]);
  queue.add([0, source]);
  for (let entry = queue.poll(); entry; entry = queue.poll()) {
    const [soFar, node] = entry;
    if (soFar > distance[node]!) {
      continue; // an outdated entry: a shorter path was found
    }
    for (const [to, weight] of graph[node]!) {
      const candidate = soFar + weight;
      if (candidate < distance[to]!) {
        distance[to] = candidate;
        previous[to] = node;
        queue.add([candidate, to]);
      }
    }
  }
  return { distance, previous };
}
