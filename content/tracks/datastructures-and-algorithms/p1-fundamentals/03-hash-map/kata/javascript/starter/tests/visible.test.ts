import assert from "node:assert/strict";
import { test } from "node:test";
import { ChainedHashMap } from "../chainedHashMap.ts";
import { stringKeys } from "../keyType.ts";

test("set, get and replace", () => {
  const ages = new ChainedHashMap<string, number>(stringKeys);
  assert.equal(ages.set("ada", 36), undefined);
  assert.equal(ages.set("ada", 37), 36);
  assert.equal(ages.get("ada"), 37);
  assert.equal(ages.size, 1);
});

test("a new map has sixteen buckets", () => {
  assert.equal(new ChainedHashMap<string, string>(stringKeys).bucketCount, 16);
});
