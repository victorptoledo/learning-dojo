import assert from "node:assert/strict";
import { test } from "node:test";
import { maxNonOverlapping, minArrows, minAssignmentCost, minRooms, nextSameBitCount, removeKDigits, singleNumber } from "../greedyBits.ts";

test("intervals", () => {
  assert.equal(maxNonOverlapping([[1, 3], [2, 4], [3, 5]]), 2);
  assert.equal(minRooms([[0, 30], [5, 10], [15, 20]]), 2);
  assert.equal(minArrows([[10, 16], [2, 8], [1, 6], [7, 12]]), 2);
});

test("digits", () => {
  assert.equal(removeKDigits("1432219", 3), "1219");
  assert.equal(removeKDigits("10200", 1), "200");
  assert.equal(removeKDigits("10", 2), "0");
});

test("bits", () => {
  assert.equal(singleNumber([4, 1, 2, 1, 2]), 4);
  assert.equal(nextSameBitCount(6), 9);
  assert.equal(minAssignmentCost([[9, 2, 7], [6, 4, 3], [5, 8, 1]]), 9);
});
