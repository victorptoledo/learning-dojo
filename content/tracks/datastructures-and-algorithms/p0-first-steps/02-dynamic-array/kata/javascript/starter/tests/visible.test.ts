import assert from "node:assert/strict";
import { test } from "node:test";
import { DynamicArray } from "../dynamicArray.ts";

test("appends and reads back", () => {
  const list = new DynamicArray<string>();
  list.add("a");
  list.add("b");
  assert.equal(list.size, 2);
  assert.equal(list.get(1), "b");
});

test("doubles when full", () => {
  const list = new DynamicArray<number>();
  assert.equal(list.capacity, 4);
  for (let i = 0; i < 5; i++) list.add(i);
  assert.equal(list.capacity, 8);
});
