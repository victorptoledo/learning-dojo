import assert from "node:assert/strict";
import { test } from "node:test";
import { combinationSum, countInversions, kthSmallest, lowerBound, minShipCapacity, searchRotated } from "../search.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 3_000;

const ascending = (a: number, b: number) => a - b;

function randomArray(random: (n: number) => number, length: number, low: number, high: number): number[] {
  return Array.from({ length }, () => low + random(high - low + 1));
}

test("lowerBound matches a scan", () => {
  const random = seeded(1);
  for (let round = 0; round < 2_000; round++) {
    const values = randomArray(random, random(10), 0, 7).sort(ascending);
    const target = random(10) - 1;
    assert.equal(lowerBound(values, target), values.filter((v) => v < target).length, `${values} → ${target}`);
  }
  assert.equal(lowerBound([], 5), 0);
});

test("lowerBound is logarithmic", () => {
  const big = Array.from({ length: 5_000_000 }, (_, i) => i);
  within(LIMIT, () => {
    for (let target = 4_800_000; target < 5_000_000; target++) assert.equal(lowerBound(big, target), target);
  });
});

test("searchRotated finds every value at every rotation", () => {
  for (let size = 1; size <= 12; size++) {
    for (let shift = 0; shift < size; shift++) {
      const values = Array.from({ length: size }, (_, i) => 10 * ((i + shift) % size));
      values.forEach((value, i) => assert.equal(searchRotated(values, value), i, `${values} → ${value}`));
      assert.equal(searchRotated(values, 5), -1, `${values}`);
      assert.equal(searchRotated(values, 1_000), -1, `${values}`);
    }
  }
  assert.equal(searchRotated([], 1), -1);
});

test("searchRotated is logarithmic", () => {
  const size = 3_000_000;
  const values = Array.from({ length: size }, (_, i) => (i + size / 3) % size);
  within(LIMIT, () => {
    for (let target = 0; target < size; target += 15) assert.equal(values[searchRotated(values, target)], target);
  });
});

function slowShip(weights: number[], days: number): number {
  for (let capacity = Math.max(...weights); ; capacity++) {
    let used = 1;
    let load = 0;
    for (const weight of weights) {
      if (load + weight > capacity) {
        used++;
        load = 0;
      }
      load += weight;
    }
    if (used <= days) return capacity;
  }
}

test("minShipCapacity matches trying every capacity", () => {
  const random = seeded(3);
  for (let round = 0; round < 300; round++) {
    const weights = randomArray(random, 1 + random(8), 1, 9);
    const days = 1 + random(weights.length);
    assert.equal(minShipCapacity(weights, days), slowShip(weights, days), `${weights} in ${days} days`);
  }
  assert.throws(() => minShipCapacity([1], 0), RangeError);
});

test("minShipCapacity searches the answer, not every capacity", () => {
  const weights = new Array<number>(200_000).fill(50_000); // the sum does not fit in 32 bits
  assert.equal(within(LIMIT, () => minShipCapacity(weights, 2)), 5_000_000_000, "half the packages per day");
  assert.equal(within(LIMIT, () => minShipCapacity(weights, 200_000)), 50_000);
});

test("kthSmallest matches sorting and leaves the input alone", () => {
  const random = seeded(4);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, 1 + random(15), -5, 4);
    const before = [...values];
    const k = 1 + random(values.length);
    assert.equal(kthSmallest(values, k), values.toSorted(ascending)[k - 1], `${values}, k = ${k}`);
    assert.deepEqual(values, before, "the input must not change");
  }
  assert.throws(() => kthSmallest([1, 2], 0), RangeError);
  assert.throws(() => kthSmallest([1, 2], 3), RangeError);
});

test("kthSmallest survives sorted and repeated inputs", () => {
  const size = 200_000;
  const sorted = Array.from({ length: size }, (_, i) => i);
  const same = sorted.map(() => 7);
  within(LIMIT, () => {
    for (const k of [1, size / 2, size]) {
      assert.equal(kthSmallest(sorted, k), k - 1);
      assert.equal(kthSmallest(same, k), 7);
    }
  });
});

test("countInversions matches counting pairs", () => {
  const random = seeded(5);
  for (let round = 0; round < 500; round++) {
    const values = randomArray(random, random(20), 0, 5);
    const before = [...values];
    const expected = values.flatMap((a, i) => values.slice(i).filter((b) => a > b)).length;
    assert.equal(countInversions(values), expected, `${values}`);
    assert.deepEqual(values, before, "the input must not change");
  }
});

test("countInversions runs in O(n log n)", () => {
  const size = 300_000;
  const reversed = Array.from({ length: size }, (_, i) => size - i);
  assert.equal(within(LIMIT, () => countInversions(reversed)), (size * (size - 1)) / 2);
});

/** How many combinations sum to the target, without listing them. */
function numberOfWays(candidates: number[], target: number): number {
  const ways = Array.from({ length: target + 1 }, (_, total) => (total === 0 ? 1 : 0));
  for (const candidate of candidates) {
    for (let total = candidate; total <= target; total++) ways[total]! += ways[total - candidate]!;
  }
  return ways[target]!;
}

function compare(a: number[], b: number[]): number {
  const i = a.findIndex((value, at) => value !== b[at]);
  return i < 0 ? a.length - b.length : a[i]! - (b[i] ?? -Infinity);
}

test("combinations are complete, valid and ordered", () => {
  const cases: [number[], number][] = [
    [[2, 3, 5], 8], [[7, 3, 2], 18], [[2], 7], [[4, 9, 6], 30], [[3, 5, 7, 11, 13], 60],
  ];
  for (const [candidates, target] of cases) {
    const before = [...candidates];
    const result = combinationSum(candidates, target);
    assert.deepEqual(candidates, before, "the input must not change");
    assert.equal(result.length, numberOfWays(candidates, target), `the number of combinations for ${target}`);
    result.forEach((combination, i) => {
      assert.equal(combination.reduce((sum, value) => sum + value), target, `${combination}`);
      assert.ok(combination.every((value) => candidates.includes(value)), `${combination}`);
      assert.deepEqual(combination, combination.toSorted(ascending), "non-decreasing");
      if (i > 0) assert.ok(compare(result[i - 1]!, combination) < 0, `lexicographic order at ${combination}`);
    });
  }
  assert.deepEqual(combinationSum([4, 6], 7), []);
});
