import assert from "node:assert/strict";
import { test } from "node:test";
import { gridDistance, minimumSpanningTree, shortestDistances, shortestPath } from "../routes.ts";
import type { Edge } from "../routes.ts";
import { UnionFind } from "../unionFind.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 5_000;

function randomEdges(random: (n: number) => number, n: number, count: number, maxWeight: number): Edge[] {
  return Array.from({ length: count }, () => [random(n), random(n), random(maxWeight + 1)] as const);
}

// ---- union-find ----

test("union-find matches naive labels", () => {
  const random = seeded(41);
  const n = 60;
  const sets = new UnionFind(n);
  let label = Array.from({ length: n }, (_, i) => i);
  for (let step = 0; step < 2_000; step++) {
    const [a, b, c, d] = [random(n), random(n), random(n), random(n)] as const;
    assert.equal(sets.union(a, b), label[a] !== label[b]);
    label = label.map((name) => (name === label[b] ? label[a]! : name));
    assert.equal(sets.connected(c, d), label[c] === label[d]);
    assert.equal(sets.size(c), label.filter((name) => name === label[c]).length);
    assert.equal(sets.components, new Set(label).size);
  }
  assert.throws(() => sets.find(n), RangeError);
  assert.throws(() => sets.find(-1), RangeError);
});

test("union-find stays fast on a chain", () => {
  const n = 1_000_000;
  within(LIMIT, () => {
    const sets = new UnionFind(n);
    for (let i = 0; i + 1 < n; i++) sets.union(i, i + 1);
    assert.equal(sets.components, 1);
    assert.equal(sets.size(0), n);
    for (let i = 0; i < n; i++) if (!sets.connected(0, i)) assert.fail(`${i} is not connected`);
  });
});

// ---- grid ----

test("grid distances", () => {
  assert.equal(gridDistance(["SE"]), 1);
  assert.equal(gridDistance(["S#E"]), -1);
  assert.equal(gridDistance(["S..", "##.", "E.."]), 6);
  assert.equal(gridDistance(["#S.", "...", "E.#"]), 3);
  for (const bad of [["S.."], ["..E"], []]) assert.throws(() => gridDistance(bad), RangeError);
});

test("a large maze is one BFS", () => {
  const size = 2_000;
  const open = ".".repeat(size);
  const wall = "#".repeat(size - 1);
  const rows = Array.from({ length: size / 4 }, () => [open, `${wall}.`, open, `.${wall}`]).flat();
  rows[0] = `S${open.slice(1)}`;
  rows[size - 2] = `${open.slice(1)}E`; // the end of a long snake
  assert.equal(within(LIMIT, () => gridDistance(rows)), (size * (size - 1)) / 2 - 1);
});

// ---- shortest paths ----

/** Slow and simple. */
function bellmanFord(n: number, edges: Edge[], source: number): number[] {
  const distance = Array.from({ length: n }, (_, node) => (node === source ? 0 : Infinity));
  for (let round = 0; round < n; round++) {
    for (const [a, b, weight] of edges) distance[b] = Math.min(distance[b]!, distance[a]! + weight);
  }
  return distance.map((d) => (d === Infinity ? -1 : d));
}

/** The cheapest way along the path; Infinity when a step has no edge. */
function cost(edges: Edge[], path: number[]): number {
  return path.slice(1).reduce((total, to, i) => {
    const weights = edges.filter((edge) => edge[0] === path[i] && edge[1] === to).map((edge) => edge[2]);
    return total + Math.min(...weights);
  }, 0);
}

test("distances and paths match Bellman-Ford", () => {
  const random = seeded(42);
  for (let round = 0; round < 300; round++) {
    const n = 1 + random(9);
    const edges = randomEdges(random, n, random(20), 9);
    const [source, target] = [random(n), random(n)];
    const context = `${n} nodes, edges ${JSON.stringify(edges)}, from ${source} to ${target}`;
    const expected = bellmanFord(n, edges, source);
    assert.deepEqual(shortestDistances(n, edges, source), expected, context);
    const path = shortestPath(n, edges, source, target);
    if (expected[target]! < 0) {
      assert.deepEqual(path, [], context);
    } else {
      assert.deepEqual([path[0], path.at(-1)], [source, target], context);
      assert.equal(cost(edges, path), expected[target], `${path} in ${context}`);
    }
  }
  assert.deepEqual(shortestPath(5, [], 3, 3), [3]);
  assert.throws(() => shortestDistances(2, [[0, 1, -1]], 0), RangeError);
});

test("Dijkstra handles a large graph", () => {
  const n = 200_000;
  const random = seeded(43);
  const edges: Edge[] = Array.from({ length: n - 1 }, (_, i) => [i, i + 1, 1_000]); // a slow road
  for (let i = 0; i < 800_000; i++) edges.push([random(n), random(n), 1 + random(100_000)]);
  const distances = within(LIMIT, () => shortestDistances(n, edges, 0));
  assert.equal(distances[0], 0);
  assert.ok(distances.every((d, i) => d >= 0 && (i === 0 || d <= distances[i - 1]! + 1_000)));
  const path = within(LIMIT, () => shortestPath(n, edges, 0, n - 1));
  assert.deepEqual([path[0], path.at(-1)], [0, n - 1]);
});

// ---- spanning trees ----

/** Prim on a list of edges: O(n × edges), fine for small graphs. */
function slowSpanningTree(n: number, edges: Edge[]): number {
  const reached = new Set([0]);
  let total = 0;
  while (reached.size < n) {
    const leaving = edges.filter(([a, b]) => reached.has(a) !== reached.has(b)).sort((x, y) => x[2] - y[2]);
    if (!leaving[0]) return -1;
    const [a, b, weight] = leaving[0];
    reached.add(a).add(b);
    total += weight;
  }
  return total;
}

test("spanning trees match Prim", () => {
  const random = seeded(44);
  for (let round = 0; round < 300; round++) {
    const n = 1 + random(9);
    const edges = randomEdges(random, n, random(25), 20);
    const before = structuredClone(edges);
    assert.equal(minimumSpanningTree(n, edges), slowSpanningTree(n, edges), `${n} nodes, ${JSON.stringify(edges)}`);
    assert.deepEqual(edges, before, "the edges must not change");
  }
  assert.equal(minimumSpanningTree(0, []), 0);
  assert.equal(minimumSpanningTree(2, []), -1);
  assert.throws(() => minimumSpanningTree(2, [[0, 1, -1]]), RangeError);
});

test("Kruskal handles a large graph", () => {
  const n = 200_000;
  const random = seeded(45);
  const edges = randomEdges(random, n, 800_000, 999_999);
  for (let i = 1; i < n; i++) edges.push([i, random(i), 1_000_000]);
  const total = within(LIMIT, () => minimumSpanningTree(n, edges));
  assert.ok(total > 0 && total < 1_000_000 * (n - 1), `the total is ${total}`);
});
