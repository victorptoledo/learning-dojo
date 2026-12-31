import assert from "node:assert/strict";
import { test } from "node:test";
import { compact, findFirst, groupBy } from "../lookup.ts";

test("compact keeps the falsy values that are not null or undefined", () => {
  assert.deepEqual(compact([0, null, "", undefined, false]), [0, "", false]);
});

test("groupBy keeps the order of the keys and of the items", () => {
  const groups = groupBy(["pear", "fig", "plum", "kiwi", "nut"], (word) => word.length);
  assert.deepEqual([...groups], [
    [4, ["pear", "plum", "kiwi"]],
    [3, ["fig", "nut"]],
  ]);
});

test("groupBy of no items is empty", () => {
  assert.equal(groupBy([], () => 1).size, 0);
});

test("findFirst returns the first match and looks no further", () => {
  const seen: number[] = [];
  const found = findFirst([1, 4, 6], (n) => {
    seen.push(n);
    return n % 2 === 0;
  });
  assert.equal(found, 4);
  assert.deepEqual(seen, [1, 4]);
});

test("findFirst without a match is undefined", () => {
  assert.equal(findFirst([1, 3], (n) => n > 5), undefined);
});
