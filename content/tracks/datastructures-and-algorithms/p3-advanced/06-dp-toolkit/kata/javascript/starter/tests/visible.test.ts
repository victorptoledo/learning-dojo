import assert from "node:assert/strict";
import { test } from "node:test";
import { editDistance, gridPaths, knapsack, longestIncreasingSubsequence, minCoins, wordBreak } from "../dp.ts";

test("the examples of the README", () => {
  const open = [[false, false, false], [false, false, false], [false, false, false]];
  assert.equal(gridPaths(open), 6);
  assert.equal(editDistance("kitten", "sitting"), 3);
  assert.equal(longestIncreasingSubsequence([10, 9, 2, 5, 3, 7, 101, 18]), 4);
  assert.equal(knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7), 9);
  assert.equal(minCoins([1, 3, 4], 6), 2);
  assert.equal(wordBreak("applepenapple", new Set(["apple", "pen"])), true);
});
