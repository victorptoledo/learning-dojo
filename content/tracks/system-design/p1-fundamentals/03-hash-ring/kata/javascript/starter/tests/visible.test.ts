import assert from "node:assert/strict";
import { test } from "node:test";
import { HashRing } from "../hashRing.ts";

test("a single node owns every key", () => {
  const ring = new HashRing(10);
  ring.add("cache-a");
  assert.equal(ring.nodeFor("user:42"), "cache-a");
  assert.equal(ring.nodeFor("user:43"), "cache-a");
});

test("the same key always lands on the same node", () => {
  const ring = new HashRing(50);
  for (const node of ["cache-a", "cache-b", "cache-c"]) {
    ring.add(node);
  }
  assert.equal(ring.nodeFor("session:7"), ring.nodeFor("session:7"));
});
