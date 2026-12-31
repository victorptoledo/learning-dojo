import assert from "node:assert/strict";
import { test } from "node:test";
import { ChainedHashMap } from "../chainedHashMap.ts";
import { numberKeys, stringKeys } from "../keyType.ts";
import type { KeyType } from "../keyType.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

test("random operations match a Map", () => {
  const random = seeded(11);
  const expected = new Map<string, number>();
  const actual = new ChainedHashMap<string, number>(stringKeys);
  for (let step = 0; step < 50_000; step++) {
    const key = `k${random(5_000)}`;
    const op = random(4);
    if (op <= 1) {
      assert.equal(actual.set(key, step), expected.get(key));
      expected.set(key, step);
    } else if (op === 2) {
      assert.equal(actual.delete(key), expected.get(key));
      expected.delete(key);
    } else {
      assert.equal(actual.get(key), expected.get(key));
      assert.equal(actual.has(key), expected.has(key));
    }
    assert.equal(actual.size, expected.size);
  }
  assert.deepEqual(actual.keys().sort(), [...expected.keys()].sort());
});

test("undefined values are kept", () => {
  const map = new ChainedHashMap<string, string | undefined>(stringKeys);
  map.set("k", undefined);
  assert.equal(map.has("k"), true);
  assert.equal(map.get("k"), undefined);
  assert.equal(map.has("other"), false);
  assert.equal(map.delete("other"), undefined);
  assert.equal(map.size, 1);
});

test("colliding hashes are told apart by equals", () => {
  // objects with the same id are equal, and every hash is the same
  const badKeys: KeyType<{ id: number }> = { hash: () => 42, equals: (a, b) => a.id === b.id };
  const map = new ChainedHashMap<{ id: number }, number>(badKeys);
  for (let id = 0; id < 2_000; id++) map.set({ id }, id);
  assert.equal(map.size, 2_000);
  assert.equal(map.longestChain(), 2_000, "every key shares one bucket");
  for (let id = 0; id < 2_000; id += 7) assert.equal(map.get({ id }), id);
  for (const id of [10, 0, 1_999]) { // in the middle and at both ends of the chain
    assert.equal(map.delete({ id }), id);
    assert.equal(map.get({ id }), undefined);
  }
  assert.equal(map.size, 1_997);
});

test("the table doubles at a load factor of three quarters", () => {
  const map = new ChainedHashMap<number, number>(numberKeys);
  for (let i = 1; i <= 12; i++) map.set(i, i);
  assert.equal(map.bucketCount, 16, "12 of 16 is exactly 0.75");
  map.set(13, 13);
  assert.equal(map.bucketCount, 32);
  map.set(13, 14);
  assert.equal(map.size, 13, "replacing does not add");
  for (let i = 0; i < 100_000; i++) {
    map.set(1_000 + i, i);
    assert.ok(map.size <= map.bucketCount * 0.75);
  }
  assert.equal(map.bucketCount, 262_144);
});

test("keys that differ only in high bits are spread", () => {
  const map = new ChainedHashMap<number, number>(numberKeys);
  within(4_000, () => {
    for (let i = 0; i < 65_536; i++) map.set(i * 65_536, i);
    for (let i = 0; i < 65_536; i++) assert.equal(map.get(i * 65_536), i);
  });
  assert.ok(map.longestChain() <= 16, `the longest chain has ${map.longestChain()} entries`);
});

test("a million operations are fast", () => {
  const map = new ChainedHashMap<number, number>(numberKeys);
  within(5_000, () => {
    for (let i = 0; i < 1_000_000; i++) map.set(i * 31, i);
    let sum = 0;
    for (let i = 0; i < 1_000_000; i++) sum += map.get(i * 31)!;
    assert.equal(sum, 499_999_500_000);
  });
});
