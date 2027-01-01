import assert from "node:assert/strict";
import { test } from "node:test";
import { QuorumStore } from "../quorumStore.ts";
import { Replica } from "../replica.ts";

const NO_QUORUM = { name: "QuorumNotReachedError" };

function cluster(w: number, r: number) {
  const replicas = [new Replica("r0"), new Replica("r1"), new Replica("r2")] as const;
  return { store: new QuorumStore(replicas, w, r), replicas };
}

test("overlap is w plus r greater than n", () => {
  const quorums = [[2, 2], [3, 1], [1, 1], [1, 2]] as const;
  assert.deepEqual(quorums.map(([w, r]) => cluster(w, r).store.overlapping()), [true, true, false, false]);
});

test("versions grow and writes reach every replica that is up", async () => {
  const { store, replicas } = cluster(2, 2);
  assert.equal(await store.put("k", "a"), 1);
  assert.equal(await store.put("k", "b"), 2);
  for (const replica of replicas) {
    assert.deepEqual(replica.stored("k"), { value: "b", version: 2 });
  }
});

test("a write succeeds with w acknowledgements and fails below", async () => {
  const { store, replicas: [r0, r1, r2] } = cluster(2, 2);
  r0.up = false;
  assert.equal(await store.put("k", "a"), 1, "two of three acknowledge");
  r1.up = false;
  await assert.rejects(store.put("k", "b"), NO_QUORUM);
  assert.deepEqual(r2.stored("k"), { value: "b", version: 2 }, "a failed write is not rolled back");
  assert.equal(r0.stored("k"), undefined);
  r0.up = true;
  r1.up = true;
  assert.equal(await store.put("k", "c"), 3, "failed writes still use up a version");
});

test("overlapping quorums hide a failed replica and repair it", async () => {
  const { store, replicas: [r0, r1] } = cluster(2, 2);
  r0.up = false;
  await store.put("cart", "2 books");
  r0.up = true;
  r1.up = false;
  assert.equal(await store.get("cart"), "2 books", "r2 is in both quorums");
  assert.deepEqual(r0.stored("cart"), { value: "2 books", version: 1 }, "r0 was repaired");
  assert.equal(store.readRepairs(), 1);
});

test("without overlap a read can be stale", async () => {
  const { store, replicas: [r0, r1, r2] } = cluster(1, 1);
  await store.put("price", "10");
  r1.up = false;
  r2.up = false;
  await store.put("price", "12");
  r0.up = false;
  r1.up = true;
  r2.up = true;
  assert.equal(await store.get("price"), "10", "W + R = 2 is not more than N = 3");
});

test("a read asks only r replicas in order", async () => {
  const { store, replicas: [r0, r1, r2] } = cluster(3, 2);
  await store.put("k", "v");
  await store.get("k");
  assert.deepEqual([r0.reads, r1.reads, r2.reads], [1, 1, 0], "two answers are enough");
  r0.up = false;
  await store.get("k");
  assert.deepEqual([r1.reads, r2.reads], [2, 1], "the next replica replaces the one that is down");
});

test("read repair fixes only stale or missing answers", async () => {
  const { store, replicas: [r0, r1, r2] } = cluster(1, 3);
  await store.put("k", "old");
  r1.up = false;
  r2.up = false;
  await store.put("k", "new");
  r1.up = true;
  r2.up = true;
  const writes = r0.writes;
  assert.equal(await store.get("k"), "new");
  assert.equal(store.readRepairs(), 2);
  assert.equal(r0.writes, writes, "r0 was already up to date");
  assert.deepEqual(r2.stored("k"), { value: "new", version: 2 });
  await store.get("k");
  assert.equal(store.readRepairs(), 2, "nothing left to repair");
});

test("a missing key reads as undefined and needs no repair", async () => {
  const { store } = cluster(2, 2);
  assert.equal(await store.get("nothing"), undefined);
  assert.equal(store.readRepairs(), 0);
});

test("a read fails without r answers", async () => {
  const { store, replicas: [r0, r1] } = cluster(1, 2);
  await store.put("k", "v");
  r0.up = false;
  r1.up = false;
  await assert.rejects(store.get("k"), NO_QUORUM);
});

test("impossible quorums are refused", () => {
  assert.throws(() => new QuorumStore([], 1, 1), RangeError);
  for (const [w, r] of [[0, 1], [4, 1], [1, 0], [1, 4]] as const) {
    assert.throws(() => cluster(w, r), RangeError);
  }
});
