import assert from "node:assert/strict";
import { test } from "node:test";
import { largest, mergeSorted } from "../heaps.ts";
import { MinHeap } from "../minHeap.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 4_000;
const ascending = (a: number, b: number) => a - b;

test("random operations match a sorted array", () => {
  const random = seeded(8);
  const expected: number[] = []; // kept in ascending order
  const heap = new MinHeap<number>(ascending);
  for (let step = 0; step < 20_000; step++) {
    if (random(3) > 0 || expected.length === 0) {
      const value = random(100);
      const at = expected.findIndex((other) => other >= value);
      expected.splice(at < 0 ? expected.length : at, 0, value);
      heap.add(value);
    } else {
      assert.equal(heap.poll(), expected.shift());
    }
    assert.equal(heap.size, expected.length);
    assert.equal(heap.peek(), expected[0]);
  }
});

test("an empty heap gives undefined and the comparator decides the order", () => {
  const heap = new MinHeap<string>((a, b) => b.length - a.length);
  assert.equal(heap.peek(), undefined);
  assert.equal(heap.poll(), undefined);
  assert.equal(heap.size, 0);
  for (const item of ["a", "ccc", "bb"]) heap.add(item);
  assert.deepEqual([heap.poll(), heap.poll(), heap.poll()], ["ccc", "bb", "a"], "the longest first");
});

test("heapify builds a valid heap in linear comparisons", () => {
  let comparisons = 0;
  const counting = (a: number, b: number) => {
    comparisons++;
    return a - b;
  };
  const size = 100_000;
  const descending = Array.from({ length: size }, (_, i) => size - i);
  const heap = MinHeap.heapify(descending, counting);
  assert.ok(comparisons < 3 * size, `${comparisons} comparisons to build a heap of ${size}`);
  assert.equal(descending[0], size, "the input must not change");
  assert.equal(heap.size, size);
  for (let i = 1; i <= 1_000; i++) assert.equal(heap.poll(), i);
  assert.equal(MinHeap.heapify([], counting).size, 0);
});

test("a million adds and polls are fast", () => {
  const random = seeded(9);
  const values = Array.from({ length: 1_000_000 }, () => random(2 ** 31));
  const heap = new MinHeap<number>(ascending);
  const polled = within(LIMIT, () => {
    for (const value of values) heap.add(value);
    return values.map(() => heap.poll()!);
  });
  assert.ok(polled.every((value, i) => i === 0 || polled[i - 1]! <= value), "ascending order");
});

test("the largest values come largest first", () => {
  const random = seeded(10);
  for (let round = 0; round < 300; round++) {
    const values = Array.from({ length: random(20) }, () => random(100) - 50);
    const before = [...values];
    const k = random(25);
    assert.deepEqual(largest(values, k), values.toSorted(ascending).reverse().slice(0, k), `${values}, k = ${k}`);
    assert.deepEqual(values, before);
  }
  const big = Array.from({ length: 3_000_000 }, () => random(2 ** 31));
  assert.equal(within(LIMIT, () => largest(big, 10)).length, 10);
});

test("mergeSorted merges everything", () => {
  const random = seeded(12);
  const arrays = Array.from({ length: 2_000 }, () =>
    Array.from({ length: random(400) }, () => random(2_000) - 1_000).sort(ascending));
  const merged = within(LIMIT, () => mergeSorted([...arrays, []]));
  assert.deepEqual(merged, arrays.flat().sort(ascending));
  assert.deepEqual(mergeSorted([]), []);
});
