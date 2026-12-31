import assert from "node:assert/strict";
import { test } from "node:test";
import { QuorumStore } from "../quorumStore.ts";
import { Replica } from "../replica.ts";

test("a value written with a quorum can be read", async () => {
  const store = new QuorumStore([new Replica("r0"), new Replica("r1"), new Replica("r2")], 2, 2);
  assert.ok(store.overlapping());
  await store.put("cart:1", "book");
  assert.equal(await store.get("cart:1"), "book");
});
