import assert from "node:assert/strict";
import { test } from "node:test";
import { BloomFilter } from "../bloomFilter.ts";

test("an added item is always found", () => {
  const filter = new BloomFilter(1024, 3);
  filter.add("user:42");
  assert.ok(filter.mightContain("user:42"));
});

test("an empty filter contains nothing", () => {
  assert.ok(!new BloomFilter(1024, 3).mightContain("user:42"));
});
