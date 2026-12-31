import assert from "node:assert/strict";
import { test } from "node:test";
import { DynamicArray } from "../dynamicArray.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

test("random operations match an array", () => {
  const random = seeded(7);
  const expected: number[] = [];
  const actual = new DynamicArray<number>();
  for (let step = 0; step < 20_000; step++) {
    const op = random(6);
    if (op <= 1 || expected.length === 0) {
      expected.push(step);
      actual.add(step);
    } else if (op === 2) {
      const i = random(expected.length + 1);
      expected.splice(i, 0, step);
      actual.insert(i, step);
    } else if (op === 3) {
      const i = random(expected.length);
      assert.equal(actual.removeAt(i), expected.splice(i, 1)[0]);
    } else if (op === 4) {
      assert.equal(actual.removeLast(), expected.pop());
    } else {
      const i = random(expected.length);
      assert.equal(actual.set(i, -step), expected[i]);
      expected[i] = -step;
    }
    assert.equal(actual.size, expected.length);
  }
  assert.deepEqual([...actual], expected);
  assert.deepEqual(expected.map((_, i) => actual.get(i)), expected);
});

test("bad indexes and an empty removal throw", () => {
  const list = new DynamicArray<string | undefined>();
  assert.throws(() => list.removeLast(), RangeError);
  assert.throws(() => list.get(0), RangeError);
  assert.throws(() => list.insert(1, "x"), RangeError);
  list.insert(0, "a");
  for (const bad of [1, -1, 0.5]) {
    assert.throws(() => list.get(bad), RangeError);
    assert.throws(() => list.set(bad, "b"), RangeError);
    assert.throws(() => list.removeAt(bad), RangeError);
  }
  assert.throws(() => list.insert(-1, "b"), RangeError);
  list.add(undefined);
  assert.deepEqual([...list], ["a", undefined]);
});

test("the capacity grows geometrically", () => {
  const list = new DynamicArray<number>();
  const capacities = [list.capacity];
  for (let i = 0; i < 1_000_000; i++) {
    list.add(i);
    if (list.capacity !== capacities.at(-1)) capacities.push(list.capacity);
  }
  assert.deepEqual(capacities, Array.from({ length: 19 }, (_, i) => 4 << i), "4, doubled until a million fit");
});

test("shrinks exactly at a quarter and never below four", () => {
  const list = new DynamicArray<number>();
  for (let i = 0; i < 64; i++) list.add(i);
  assert.equal(list.capacity, 64);
  while (list.size > 17) list.removeLast();
  assert.equal(list.capacity, 64, "17 of 64 is above a quarter");
  list.removeLast();
  assert.equal(list.capacity, 32, "16 of 64 is a quarter");
  while (list.size > 0) list.removeAt(0);
  assert.equal(list.capacity, 4);
});

test("adding and removing at a boundary does not thrash", () => {
  const list = new DynamicArray<number>();
  for (let i = 0; i < 1024; i++) list.add(i);
  let changes = 0;
  let last = list.capacity;
  for (let i = 0; i < 100_000; i++) {
    list.add(i);
    list.removeLast();
    if (list.capacity !== last) changes++;
    last = list.capacity;
  }
  assert.ok(changes <= 2, `the capacity changed ${changes} times`);
});

test("millions of appends and removals are fast", () => {
  const list = new DynamicArray<number>();
  within(4_000, () => {
    for (let i = 0; i < 3_000_000; i++) list.add(1);
    for (let i = 0; i < 3_000_000; i++) list.removeLast();
  });
  assert.equal(list.size, 0);
});
