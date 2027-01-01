import assert from "node:assert/strict";
import { test } from "node:test";
import { BloomFilter } from "../bloomFilter.ts";
import { hash128 } from "../hashing.ts";

function filled(items = 10_000): BloomFilter {
  const filter = BloomFilter.forCapacity(10_000, 0.01);
  for (let i = 0; i < items; i++) {
    filter.add(`in-${i}`);
  }
  return filter;
}

function positions(item: string): bigint[] {
  const [h1, h2] = hash128(item);
  return [0n, 1n, 2n].map((i) => (h1 + i * h2) % 1000n);
}

test("the bits set are the double hashing positions", () => {
  const filter = new BloomFilter(1000, 3);
  filter.add("x");
  const set = new Set(positions("x"));
  assert.equal(filter.bitsSet(), set.size);
  assert.equal(filter.itemsAdded(), 1);
  assert.ok(filter.mightContain("x"));
  for (let i = 0; i < 3000; i++) {
    const expected = positions(`probe-${i}`).every((p) => set.has(p));
    assert.equal(filter.mightContain(`probe-${i}`), expected, `probe-${i}`);
  }
});

test("there are no false negatives", () => {
  const filter = filled();
  for (let i = 0; i < 10_000; i++) {
    assert.ok(filter.mightContain(`in-${i}`), `in-${i} was added`);
  }
});

test("the false positive rate stays close to the target", () => {
  const filter = filled();
  let falsePositives = 0;
  for (let i = 0; i < 100_000; i++) {
    if (filter.mightContain(`out-${i}`)) falsePositives++;
  }
  const rate = falsePositives / 100_000;
  assert.ok(rate < 0.02, `false-positive rate ${rate}`);
  assert.ok(rate > 0.002, `a rate of ${rate} means the filter is far bigger or uses other positions`);
});

test("capacity sizing follows the formulas", () => {
  for (const [items, rate, bits, hashes] of [[1000, 0.01, 9586, 7], [1000, 0.001, 14378, 10], [1, 0.5, 2, 1]] as const) {
    const filter = BloomFilter.forCapacity(items, rate);
    assert.deepEqual([filter.bitCount(), filter.hashCount()], [bits, hashes]);
  }
});

test("the expected rate grows with the items", () => {
  const filter = BloomFilter.forCapacity(1000, 0.01);
  assert.equal(filter.expectedFalsePositiveRate(), 0);
  for (let i = 0; i < 1000; i++) filter.add(`item-${i}`);
  const rate = filter.expectedFalsePositiveRate();
  assert.ok(rate > 0.008 && rate < 0.012, `expected about 1 %, got ${rate}`);
  for (let i = 1000; i < 3000; i++) filter.add(`item-${i}`);
  assert.ok(filter.expectedFalsePositiveRate() > 0.1, "an overfilled filter degrades");
  assert.equal(filter.itemsAdded(), 3000);
});

test("adding the same item again sets no new bits", () => {
  const filter = new BloomFilter(4096, 5);
  filter.add("same");
  const bits = filter.bitsSet();
  filter.add("same");
  assert.equal(filter.bitsSet(), bits);
  assert.equal(filter.itemsAdded(), 2);
  assert.ok(!new BloomFilter(4096, 5).mightContain("same"));
});

test("the array holds bits, not booleans", () => {
  const held = Object.values(new BloomFilter(8_000_000, 3));
  assert.ok(
    held.some((value) => ArrayBuffer.isView(value) && value.byteLength < 1_100_000),
    "8,000,000 bits fit in one million bytes: use a typed array",
  );
});

test("impossible filters are refused", () => {
  assert.throws(() => new BloomFilter(0, 3), RangeError);
  assert.throws(() => new BloomFilter(100, 0), RangeError);
  for (const [items, rate] of [[0, 0.01], [100, 0], [100, 1], [2 ** 50, 0.01]] as const) {
    assert.throws(() => BloomFilter.forCapacity(items, rate), RangeError);
  }
});
