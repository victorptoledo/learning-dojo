import assert from "node:assert/strict";
import { test } from "node:test";
import { lastOf, readNumbers, total } from "@dojo/sound";

test("readNumbers accepts lists of numbers", () => {
  assert.deepEqual(readNumbers("[1, 2.5, -3]"), [1, 2.5, -3]);
  assert.deepEqual(readNumbers("[]"), []);
});

test("readNumbers checks every element", () => {
  for (const json of ['[1, "2"]', "[1, null]", "[[1]]"]) {
    assert.throws(() => readNumbers(json), new TypeError("not a list of numbers"), json);
  }
});

test("readNumbers refuses other values and text that is not JSON", () => {
  for (const json of ["{}", '{"length": 0}', "7", "null", '"12"', "", "[1,"]) {
    assert.throws(() => readNumbers(json), new TypeError("not a list of numbers"), json);
  }
});

test("lastOf a list and of an empty one", () => {
  assert.equal(lastOf([1, 2, 3]), 3);
  assert.equal(lastOf([]), undefined);
});

test("total leaves its argument alone", () => {
  const items = [10, 9, 2];
  assert.deepEqual(total(items), { sum: 21, biggest: 10 });
  assert.deepEqual(items, [10, 9, 2]);
  assert.deepEqual(total([]), { sum: 0, biggest: undefined });
});
