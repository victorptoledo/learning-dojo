import assert from "node:assert/strict";
import { test } from "node:test";
import { HashRing } from "../hashRing.ts";
import { ShardedClient } from "../shardedClient.ts";
import { MemoryShard } from "./memoryShard.ts";

const UNAVAILABLE = { name: "UnavailableError" };

function cluster(names: string, replicas: number, threshold: number) {
  const shards = new Map([...names].map((name) => [name, new MemoryShard()]));
  return { shards, client: new ShardedClient(shards, 100, replicas, threshold) };
}

function preference(key: string, replicas: number, names: string): string[] {
  const ring = new HashRing(100);
  for (const name of names) ring.add(name);
  return ring.nodesFor(key, replicas);
}

test("writes go to the replicas of the preference list", async () => {
  const { client, shards } = cluster("abcd", 2, 3);
  for (let i = 0; i < 50; i++) {
    assert.equal(await client.put(`k${i}`, `v${i}`), 2);
    const holders = [...shards].filter(([, shard]) => shard.data.has(`k${i}`)).map(([name]) => name);
    assert.deepEqual(holders, preference(`k${i}`, 2, "abcd").sort());
  }
});

test("a failing replica is marked down after consecutive failures", async () => {
  const { client, shards } = cluster("abc", 2, 2);
  const owner = preference("user:1", 2, "abc")[0]!;
  const broken = shards.get(owner)!;
  broken.failing = true;
  assert.equal(await client.put("user:1", "x"), 1, "the other replica still acknowledges");
  assert.ok(client.healthy().includes(owner), "one failure is not enough");
  assert.equal(await client.put("user:1", "y"), 1);
  assert.ok(!client.healthy().includes(owner), "two consecutive failures mark it down");
  const calls = broken.puts;
  await client.put("user:1", "z");
  assert.equal(broken.puts, calls, "a shard that is down is not called");
  assert.equal(await client.get("user:1"), "z");
});

test("a success resets the failure count", async () => {
  const { client, shards } = cluster("abc", 1, 2);
  const shard = shards.get(preference("order:9", 1, "abc")[0]!)!;
  shard.failing = true;
  await assert.rejects(client.put("order:9", "1"), UNAVAILABLE);
  shard.failing = false;
  assert.equal(await client.put("order:9", "2"), 1);
  shard.failing = true;
  await assert.rejects(client.put("order:9", "3"), UNAVAILABLE);
  assert.deepEqual(client.healthy(), ["a", "b", "c"], "fail, succeed, fail is not two in a row");
});

test("reads fall back to the next replica", async () => {
  const { client, shards } = cluster("abc", 2, 1);
  await client.put("cart:5", "3 items");
  const owner = preference("cart:5", 2, "abc")[0]!;
  shards.get(owner)!.failing = true;
  assert.equal(await client.get("cart:5"), "3 items");
  assert.ok(!client.healthy().includes(owner));
});

test("the bloom filters skip shards that never saw the key", async () => {
  const { client, shards } = cluster("abc", 2, 3);
  assert.equal(await client.get("never-written"), undefined);
  assert.equal(client.skippedByFilter(), 2);
  assert.deepEqual([...shards.values()].map((shard) => shard.gets), [0, 0, 0], "nobody is asked for it");
  await client.put("known", "v");
  assert.equal(await client.get("known"), "v");
  assert.equal(client.skippedByFilter(), 2);
});

test("when every replica is down writes fail and reads are empty", async () => {
  const { client, shards } = cluster("abc", 2, 1);
  await client.put("session:3", "token");
  for (const owner of preference("session:3", 2, "abc")) shards.get(owner)!.failing = true;
  await assert.rejects(client.put("session:3", "new"), UNAVAILABLE);
  assert.equal(await client.get("session:3"), undefined);
});

test("probe brings back only shards that answer", async () => {
  const { client, shards } = cluster("abc", 3, 1);
  for (const shard of shards.values()) shard.failing = true;
  await assert.rejects(client.put("k", "v"), UNAVAILABLE);
  assert.deepEqual(client.healthy(), []);
  const a = shards.get("a")!;
  const b = shards.get("b")!;
  a.failing = false;
  b.failing = false;
  b.answersPing = false;
  await client.probe();
  assert.deepEqual(client.healthy(), ["a"]);
  assert.equal(await client.put("k", "v"), 1);
  const pings = a.pings;
  await client.probe();
  assert.equal(a.pings, pings, "healthy shards are not pinged");
});

test("invalid clients are refused", () => {
  const one = new Map([["a", new MemoryShard()]]);
  assert.throws(() => new ShardedClient(new Map(), 10, 1, 1), RangeError);
  assert.throws(() => new ShardedClient(one, 0, 1, 1), RangeError);
  assert.throws(() => new ShardedClient(one, 10, 0, 1), RangeError);
  assert.throws(() => new ShardedClient(one, 10, 1, 0), RangeError);
});
