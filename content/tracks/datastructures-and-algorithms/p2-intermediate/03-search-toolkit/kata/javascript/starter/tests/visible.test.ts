import assert from "node:assert/strict";
import { test } from "node:test";
import { combinationSum, countInversions, kthSmallest, lowerBound, minShipCapacity, searchRotated } from "../search.ts";

test("the examples of the README", () => {
  assert.equal(lowerBound([1, 3, 3, 3, 8], 3), 1);
  assert.equal(searchRotated([30, 40, 50, 10, 20], 10), 3);
  assert.equal(minShipCapacity([3, 2, 2, 4, 1, 4], 3), 6);
  assert.equal(kthSmallest([5, 1, 3, 2, 4], 3), 3);
  assert.equal(countInversions([2, 4, 1, 3, 5]), 3);
  assert.deepEqual(combinationSum([2, 3, 5], 8), [[2, 2, 2, 2], [2, 3, 3], [3, 5]]);
});
