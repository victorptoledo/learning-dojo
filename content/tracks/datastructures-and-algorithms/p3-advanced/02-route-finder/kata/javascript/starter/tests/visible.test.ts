import assert from "node:assert/strict";
import { test } from "node:test";
import { gridDistance, minimumSpanningTree, shortestDistances, shortestPath } from "../routes.ts";
import type { Edge } from "../routes.ts";
import { UnionFind } from "../unionFind.ts";

test("union-find merges sets", () => {
  const sets = new UnionFind(4);
  assert.equal(sets.union(0, 1), true);
  assert.equal(sets.connected(0, 1), true);
  assert.equal(sets.components, 3);
});

test("small graphs", () => {
  assert.equal(gridDistance(["S.#.", ".##E", "...."]), 6);
  const edges: Edge[] = [[0, 1, 4], [0, 2, 1], [2, 1, 2], [1, 3, 1]];
  assert.deepEqual(shortestDistances(4, edges, 0), [0, 3, 1, 4]);
  assert.deepEqual(shortestPath(4, edges, 0, 3), [0, 2, 1, 3]);
  assert.equal(minimumSpanningTree(4, edges), 4);
});
