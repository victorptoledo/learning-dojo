import assert from "node:assert/strict";
import { test } from "node:test";
import { findCycles } from "../fitness/cycles.ts";
import { ratchet } from "../fitness/ratchet.ts";

function foldersOf(folders: Record<string, string[]>): Map<string, Set<string>> {
  return new Map(Object.entries(folders).map(([folder, uses]) => [folder, new Set(uses)]));
}

test("a line has no cycle", () => {
  assert.deepEqual(findCycles(foldersOf({ a: ["b"], b: ["c"], c: [] })), []);
});

test("a long cycle is one group", () => {
  assert.deepEqual(findCycles(foldersOf({ z: ["y"], y: ["x"], x: ["z", "w"], w: [] })), [["x", "y", "z"]]);
});

test("two separate cycles are sorted by their first name", () => {
  const folders = foldersOf({ m: ["n"], n: ["m", "b"], b: ["a"], a: ["b"], q: ["m"] });
  assert.deepEqual(findCycles(folders), [
    ["a", "b"],
    ["m", "n"],
  ]);
});

test("a target missing from the keys is not a problem", () => {
  assert.deepEqual(findCycles(foldersOf({ a: ["elsewhere"] })), []);
});

test("the ratchet reports new and fixed violations apart", () => {
  assert.deepEqual(ratchet(new Set(["x", "y"]), new Set(["y", "x"])), { newViolations: [], fixed: [] });
  assert.deepEqual(ratchet(new Set(["x", "y", "a"]), new Set(["y"])), { newViolations: [], fixed: ["a", "x"] });
  assert.deepEqual(ratchet(new Set(["x"]), new Set(["x", "q", "b"])), { newViolations: ["b", "q"], fixed: [] });
});
