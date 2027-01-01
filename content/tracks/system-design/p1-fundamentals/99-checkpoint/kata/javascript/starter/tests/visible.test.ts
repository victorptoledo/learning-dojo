import assert from "node:assert/strict";
import { test } from "node:test";
import { ShardedClient } from "../shardedClient.ts";
import { MemoryShard } from "./memoryShard.ts";

test("a value written can be read back", async () => {
  const shards = new Map(["a", "b", "c"].map((name) => [name, new MemoryShard()]));
  const client = new ShardedClient(shards, 50, 2, 3);
  assert.equal(await client.put("user:42", "Ada"), 2);
  assert.equal(await client.get("user:42"), "Ada");
});
