import assert from "node:assert/strict";
import { test } from "node:test";
import { countAll, findAll, longestRepeated, prefixFunction, smallestPeriod } from "../textSearch.ts";

test("the prefix function and overlapping matches", () => {
  assert.deepEqual(prefixFunction("ababaca"), [0, 0, 1, 2, 3, 0, 1]);
  assert.deepEqual(findAll("aaaa", "aa"), [0, 1, 2]);
  assert.deepEqual(findAll("xyababab", "abab"), [2, 4]);
});

test("periods", () => {
  assert.equal(smallestPeriod("abcabcabc"), 3);
  assert.equal(smallestPeriod("abcab"), 5);
  assert.equal(smallestPeriod("zzzz"), 1);
});

test("many patterns and repeats", () => {
  assert.deepEqual(countAll("banana", ["ana", "nan", "xyz"]), new Map([["ana", 2], ["nan", 1], ["xyz", 0]]));
  assert.equal(longestRepeated("banana"), "ana");
  assert.equal(longestRepeated("abc"), "");
});
