import assert from "node:assert/strict";
import { test } from "node:test";
import { Fenwick, MaxTree, SparseMin, applyRangeAdds } from "../rangeToolkit.ts";

test("range adds", () => {
  assert.deepEqual(applyRangeAdds(6, [[1, 4, 10], [3, 6, 5], [0, 1, -2]]), [-2, 10, 10, 15, 5, 5]);
});

test("Fenwick sums, updates and search", () => {
  const f = new Fenwick([3, 0, 4, 1, 5]);
  assert.equal(f.sum(0, 5), 13);
  assert.equal(f.sum(2, 4), 5);
  assert.equal(f.sum(3, 3), 0);
  f.add(1, 2); // 3, 2, 4, 1, 5
  assert.equal(f.sum(0, 3), 9);
  assert.equal(f.firstReaching(3), 0);
  assert.equal(f.firstReaching(4), 1);
  assert.equal(f.firstReaching(15), 4);
  assert.equal(f.firstReaching(16), -1);
});

test("SparseMin and MaxTree", () => {
  const values = [5, 2, 8, 2, 9, 1];
  const sparse = new SparseMin(values);
  assert.equal(sparse.min(0, 4), 2);
  assert.equal(sparse.min(2, 6), 1);
  const tree = new MaxTree(values);
  assert.equal(tree.max(0, 6), 9);
  assert.equal(tree.argMax(0, 4), 2);
  tree.set(0, 9);
  assert.equal(tree.argMax(0, 6), 0, "ties go to the first position");
});
