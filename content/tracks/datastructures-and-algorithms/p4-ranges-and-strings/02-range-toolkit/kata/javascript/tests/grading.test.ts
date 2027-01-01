import assert from "node:assert/strict";
import { test } from "node:test";
import { Fenwick, MaxTree, SparseMin, applyRangeAdds } from "../rangeToolkit.ts";
import type { Update } from "../rangeToolkit.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 5_000;

type Random = (n: number) => number;

const numbers = (random: Random, length: number, low: number, high: number) =>
  Array.from({ length }, () => low + random(high - low + 1));

const sum = (values: number[]) => values.reduce((a, b) => a + b, 0);

function randomRange(random: Random, n: number, least = 0): [lo: number, hi: number] {
  const lo = random(n - least + 1);
  return [lo, lo + least + random(n - lo - least + 1)];
}

// ---- correctness against loops ----

test("range adds match a loop", () => {
  const random = seeded(1);
  for (let round = 0; round < 200; round++) {
    const n = random(12);
    const updates = Array.from({ length: random(8) }, (): Update => [...randomRange(random, n), random(21) - 10]);
    const expected = Array.from({ length: n }, (_, i) =>
      sum(updates.filter(([lo, hi]) => lo <= i && i < hi).map(([, , delta]) => delta)));
    assert.deepEqual(applyRangeAdds(n, updates), expected, `${n} positions, ${JSON.stringify(updates)}`);
  }
  assert.deepEqual(applyRangeAdds(0, [[0, 0, 7]]), []);
  assert.deepEqual(applyRangeAdds(1, [[0, 1, 2e9], [0, 1, 1e9]]), [3e9]);
});

test("Fenwick matches a plain array", () => {
  const random = seeded(2);
  for (let round = 0; round < 200; round++) {
    const n = random(20);
    const plain = numbers(random, n, -9, 9);
    const f = new Fenwick(plain);
    const expected = [...plain];
    assert.equal(f.size, n);
    for (let step = 0; step < 40; step++) {
      if (n > 0 && random(2) === 0) {
        const [i, value] = [random(n), random(19) - 9];
        if (random(2) === 0) {
          f.set(i, value);
          expected[i] = value;
        } else {
          f.add(i, value);
          expected[i]! += value;
        }
        assert.equal(f.get(i), expected[i]);
      }
      const [lo, hi] = randomRange(random, n);
      assert.equal(f.sum(lo, hi), sum(expected.slice(lo, hi)), `sum(${lo}, ${hi}) of ${expected}`);
    }
  }
  assert.equal(new Fenwick([2e9, 2e9, 2e9]).sum(0, 3), 6e9);
});

test("the constructor copies its array", () => {
  const values = [1, 2, 3];
  const [f, sparse, tree] = [new Fenwick(values), new SparseMin(values), new MaxTree(values)];
  values.splice(0, 2, 100, -100);
  assert.deepEqual([f.sum(0, 3), f.get(0), f.firstReaching(2)], [6, 1, 1]);
  assert.equal(sparse.min(0, 3), 1);
  assert.equal(tree.max(0, 3), 3);
});

test("the search by prefix matches a scan", () => {
  const random = seeded(3);
  for (let round = 0; round < 300; round++) {
    const plain = numbers(random, 1 + random(40), 0, 5);
    const f = new Fenwick(plain);
    for (let step = 0; step < 10; step++) {
      const i = random(plain.length);
      plain[i] = random(6);
      f.set(i, plain[i]!);
      const target = 1 + random(sum(plain) + 3);
      const expected = plain.findIndex((_, p) => sum(plain.slice(0, p + 1)) >= target);
      assert.equal(f.firstReaching(target), expected, `firstReaching(${target}) of ${plain}`);
    }
  }
  assert.equal(new Fenwick([]).firstReaching(1), -1);
  assert.equal(new Fenwick([0, 0, 0, 0, 0, 0, 1]).firstReaching(1), 6, "zeros are skipped");
  assert.equal(new Fenwick([3e9, 3e9, 3e9]).firstReaching(5e9), 1);
});

test("the search by prefix needs a positive target and no negative values", () => {
  const f = new Fenwick([2, -1, 4]);
  assert.throws(() => f.firstReaching(1), { name: "Error" });
  f.set(1, 0);
  assert.equal(f.firstReaching(3), 2);
  assert.throws(() => f.firstReaching(0), RangeError);
  f.add(2, -10);
  assert.throws(() => f.firstReaching(1), { name: "Error" });
  f.add(2, 10);
  assert.equal(f.firstReaching(1), 0);
});

test("SparseMin and MaxTree match loops", () => {
  const random = seeded(4);
  for (let round = 0; round < 200; round++) {
    const n = 1 + random(30);
    const plain = numbers(random, n, -6, 6); // small values: many ties
    const [sparse, tree] = [new SparseMin(plain), new MaxTree(plain)];
    for (let step = 0; step < 30; step++) {
      const [lo, hi] = randomRange(random, n, 1);
      assert.equal(sparse.min(lo, hi), Math.min(...plain.slice(lo, hi)), `min(${lo}, ${hi}) of ${plain}`);
    }
    const changed = [...plain];
    for (let step = 0; step < 30; step++) {
      if (random(2) === 0) {
        const i = random(n);
        changed[i] = random(13) - 6;
        tree.set(i, changed[i]!);
      }
      const [lo, hi] = randomRange(random, n, 1);
      const max = Math.max(...changed.slice(lo, hi));
      assert.equal(tree.max(lo, hi), max, `max(${lo}, ${hi}) of ${changed}`);
      assert.equal(tree.argMax(lo, hi), changed.indexOf(max, lo), `argMax(${lo}, ${hi}) of ${changed}`);
    }
  }
});

test("bad ranges and indexes are refused", () => {
  const values = [4, 5, 6];
  const [f, sparse, tree] = [new Fenwick(values), new SparseMin(values), new MaxTree(values)];
  for (const [lo, hi] of [[-1, 2], [0, 4], [2, 1]] as const) {
    assert.throws(() => f.sum(lo, hi), RangeError);
    assert.throws(() => sparse.min(lo, hi), RangeError);
    assert.throws(() => tree.argMax(lo, hi), RangeError);
    assert.throws(() => applyRangeAdds(3, [[lo, hi, 1]]), RangeError);
  }
  for (const outside of [3, -1]) {
    assert.throws(() => f.add(outside, 1), RangeError);
    assert.throws(() => f.set(outside, 1), RangeError);
    assert.throws(() => f.get(outside), RangeError);
    assert.throws(() => tree.set(outside, 1), RangeError);
  }
  assert.throws(() => sparse.min(1, 1), RangeError);
  assert.throws(() => tree.max(2, 2), RangeError);
  assert.throws(() => applyRangeAdds(-1, []), RangeError);
  assert.equal(f.sum(1, 1), 0);
  assert.equal(f.sum(0, 3), 15, "nothing above changed the values");
});

// ---- scale ----

test("many range adds", () => {
  const n = 300_000;
  const random = seeded(5);
  const updates = Array.from({ length: n }, (): Update => [random(n / 10), n - random(n / 10), 1]);
  assert.equal(within(LIMIT, () => applyRangeAdds(n, updates))[n / 2], n);
});

test("Fenwick with a million values", () => {
  const n = 1_000_000;
  const random = seeded(6);
  const values = Array.from({ length: n }, () => random(101));
  within(LIMIT, () => {
    const f = new Fenwick(values);
    for (let step = 0; step < 400_000; step++) {
      f.add(random(n), random(10));
      const lo = random(n / 2);
      const total = f.sum(lo, lo + n / 2);
      const position = f.firstReaching(1 + random(45_000_000)); // the total is about 50 million
      if (total <= 0 || position < 0) assert.fail(`the sum is ${total} and the position ${position}`);
    }
  });
});

test("SparseMin with half a million values", () => {
  const n = 500_000;
  const random = seeded(7);
  const values = numbers(random, n, -1_000_000, 1_000_000);
  within(LIMIT, () => {
    const sparse = new SparseMin(values);
    for (let step = 0; step < 2_000_000; step++) {
      const lo = random(n / 2);
      if (sparse.min(lo, lo + 1 + random(n / 2)) > values[lo]!) assert.fail(`a wrong minimum from ${lo}`);
    }
  });
});

test("MaxTree with half a million values", () => {
  const n = 500_000;
  const random = seeded(8);
  const values = numbers(random, n, -1_000_000, 1_000_000);
  within(LIMIT, () => {
    const tree = new MaxTree(values);
    for (let step = 0; step < 500_000; step++) {
      tree.set(random(n), random(2_000_000) - 1_000_000);
      const [lo, length] = [random(n / 2), 1 + random(n / 2)];
      const position = tree.argMax(lo, lo + length);
      if (position < lo || position >= lo + length) assert.fail(`${position} is not in the range from ${lo}`);
    }
  });
});
