import assert from "node:assert/strict";
import { test } from "node:test";
import { balanced, countSubarraysWithSum, longestUniqueRun, nextGreater, pairWithSum, shortestWindowWithSum } from "../sequences.ts";

test("the examples of the README", () => {
  assert.deepEqual(pairWithSum([1, 2, 4, 4, 7, 11], 8), [0, 4]);
  assert.equal(longestUniqueRun("abcabcbb"), 3);
  assert.deepEqual(nextGreater([2, 1, 2, 4, 3]), [4, 2, 4, -1, -1]);
  assert.equal(balanced("f(a[i]) { return; }"), true);
  assert.equal(balanced("([)]"), false);
  assert.equal(countSubarraysWithSum([1, 1, 1], 2), 2);
  assert.equal(shortestWindowWithSum([2, 3, 1, 2, 4, 3], 7), 2);
});
