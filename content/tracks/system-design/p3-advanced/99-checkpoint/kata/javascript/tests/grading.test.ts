import assert from "node:assert/strict";
import { test } from "node:test";
import { hash64 } from "../hashing.ts";
import { Node } from "../node.ts";
import { ReplicatedStore } from "../replicatedStore.ts";
import { Session } from "../session.ts";

const LOST = { name: "LostWriteError" };
const NO_LEADER = { name: "LeaderUnavailableError" };

const nodes = (...names: string[]) => names.map((name) => new Node(name));

function onePartition() {
  const [a, b, c, d] = [new Node("a"), new Node("b"), new Node("c"), new Node("d")] as const;
  return { a, b, c, d };
}

const failover = (oldLeader: string, newLeader: string, epoch: number, lostWrites: number) => ({
  partition: 0,
  oldLeader,
  newLeader,
  epoch,
  lostWrites,
});

function keyIn(store: ReplicatedStore, partition: number): string {
  for (let i = 0; ; i++) {
    if (store.partitionFor(`key-${i}`) === partition) return `key-${i}`;
  }
}

test("the constructor rejects empty and repeated nodes", () => {
  assert.throws(() => new ReplicatedStore([]), RangeError);
  assert.throws(() => new ReplicatedStore([nodes("a"), []]), RangeError);
  assert.throws(() => new ReplicatedStore([nodes("a", "b"), nodes("c", "a")]), RangeError);
});

test("keys go to the leader of their partition", () => {
  const partitions = [nodes("a1", "a2"), nodes("b1", "b2"), nodes("c1", "c2")];
  const store = new ReplicatedStore(partitions);
  const session = new Session();
  const expected = [0, 0, 0];
  for (let i = 0; i < 60; i++) {
    const key = `user:${i}`;
    const partition = store.partitionFor(key);
    assert.equal(partition, Number(hash64(key) % 3n));
    expected[partition]! += 1;
    assert.equal(store.put(session, key, `v${i}`), expected[partition], "positions count per partition");
  }
  assert.deepEqual(partitions.map(([leader]) => leader!.position), expected);
  assert.deepEqual(partitions.map(([, follower]) => follower!.position), [0, 0, 0], "only replicate ships");
  assert.equal(store.leaderOf(1), "b1");
  assert.equal(store.epochOf(2), 1);
  for (const partition of [3, -1]) {
    assert.throws(() => store.leaderOf(partition), RangeError);
    assert.throws(() => store.epochOf(partition), RangeError);
  }
});

test("replicate ships entries in order up to the limit", () => {
  const { a, b, c } = onePartition();
  const store = new ReplicatedStore([[a, b, c]]);
  const session = new Session();
  for (let i = 1; i <= 5; i++) store.put(session, `k${i}`, `v${i}`);
  assert.equal(store.lag("b"), 5);
  assert.equal(store.lag("a"), 0, "the leader is never behind itself");
  assert.throws(() => store.replicate(0), RangeError);
  assert.throws(() => store.lag("zed"), RangeError);
  assert.equal(store.replicate(2), 4);
  assert.deepEqual([store.lag("b"), store.lag("c")], [3, 3]);
  c.crash();
  assert.equal(store.replicate(10), 3, "a follower that is down is skipped");
  assert.equal(store.lag("b"), 0);
  c.restart();
  assert.equal(store.replicate(10), 3);
  assert.equal(store.replicate(10), 0);
  assert.equal(c.get("k5"), "v5");
});

test("read your writes picks the first follower that has the write", () => {
  const { a: leader, b, c } = onePartition();
  const store = new ReplicatedStore([[leader, b, c]]);
  const ada = new Session();
  store.put(ada, "k", "old");
  store.replicate(10);
  store.put(ada, "k", "new");
  b.crash();
  store.replicate(10); // only c has "new"
  b.restart();
  assert.equal(store.get(ada, "k"), "new");
  assert.deepEqual([leader.reads, b.reads, c.reads], [0, 0, 1], "c is the first one with the write");
  assert.equal(store.get(new Session(), "k"), "old", "a fresh session takes the first follower, b");
  assert.equal(b.reads, 1);
  store.put(ada, "k", "newest");
  assert.equal(store.get(ada, "k"), "newest", "nobody has it yet: the leader answers");
  assert.equal(leader.reads, 1);
});

test("monotonic reads never go back in time", () => {
  const { a, b, c } = onePartition();
  const store = new ReplicatedStore([[a, b, c]]);
  const writer = new Session();
  const reader = new Session();
  store.put(writer, "comment", "first");
  store.replicate(10);
  store.put(writer, "comment", "edited");
  b.crash();
  store.replicate(10); // b at 1, c at 2
  b.restart();
  c.crash();
  assert.equal(store.get(reader, "comment"), "first", "b is the only follower up");
  c.restart();
  assert.equal(store.get(reader, "comment"), "first");
  b.crash();
  assert.equal(store.get(reader, "comment"), "edited", "c is ahead: the reader moves forward");
  b.restart();
  const bReads = b.reads;
  assert.equal(store.get(reader, "comment"), "edited", "b is behind what the reader saw");
  assert.equal(b.reads, bReads, "the reader must not be sent back to b");
  assert.deepEqual(reader.token(0), { epoch: 1, position: 2 });
});

test("followers keep serving reads while the leader is down", () => {
  const { a, b } = onePartition();
  const store = new ReplicatedStore([[a, b]]);
  const old = new Session();
  const fresh = new Session();
  store.put(old, "k", "1");
  store.replicate(10);
  store.put(fresh, "k", "2");
  a.crash();
  assert.equal(store.get(old, "k"), "1", "b has everything this session saw");
  assert.equal(store.get(new Session(), "k"), "1");
  assert.throws(() => store.get(fresh, "k"), NO_LEADER, "only the leader had write 2");
  assert.throws(() => store.put(old, "k", "3"), NO_LEADER);
  assert.equal(store.replicate(10), 0, "a partition without a leader replicates nothing");
});

test("failover needs a dead leader and a live follower", () => {
  const { a, b, c } = onePartition();
  const store = new ReplicatedStore([[a, b, c]]);
  assert.throws(() => store.failover(0), { name: "Error", message: /^(?!todo)/ }, "the leader is up");
  assert.throws(() => store.failover(1), RangeError);
  [a, b, c].forEach((node) => node.crash());
  assert.throws(() => store.failover(0), NO_LEADER);
  assert.equal(store.leaderOf(0), "a", "a failed failover changes nothing");
  assert.equal(store.epochOf(0), 1);
});

test("failover takes the most advanced follower, ties by list order", () => {
  const { a, b, c, d } = onePartition();
  const store = new ReplicatedStore([[a, b, c, d]]);
  const session = new Session();
  store.put(session, "k", "1");
  store.put(session, "k", "2");
  store.replicate(10);
  a.crash();
  assert.deepEqual(store.failover(0), failover("a", "b", 2, 0), "b, c and d tie at 2: b comes first");
  assert.equal(store.get(session, "k"), "2");
  assert.equal(store.put(session, "k", "3"), 3, "the new leader continues the log");
  assert.deepEqual(session.token(0), { epoch: 2, position: 3 });
  assert.equal(b.entriesAfter(2, 1)[0]?.epoch, 2, "new writes carry the new epoch");
  assert.equal(store.replicate(10), 2, "c and d follow b; a is down");
});

test("a session whose writes survived keeps its guarantees", () => {
  const { a, b, c } = onePartition();
  const store = new ReplicatedStore([[a, b, c]]);
  const kept = new Session();
  const lost = new Session();
  store.put(kept, "k", "kept");
  store.replicate(10);
  store.put(lost, "k", "lost");
  a.crash();
  assert.equal(store.failover(0).lostWrites, 1, "one acknowledged write nobody else had");
  assert.equal(store.get(kept, "k"), "kept");
  assert.equal(store.put(kept, "k", "after"), 2);
  assert.equal(store.get(kept, "k"), "after");
  for (let i = 0; i < 2; i++) {
    assert.throws(() => store.get(lost, "k"), LOST);
    assert.throws(() => store.put(lost, "k", "again"), LOST, "every call fails: start a new session");
  }
});

test("partitions fail over independently", () => {
  const { a, b, c, d } = onePartition();
  const store = new ReplicatedStore([[a, b], [c, d]]);
  const session = new Session();
  const inFirst = keyIn(store, 0);
  const inSecond = keyIn(store, 1);
  store.put(session, inFirst, "1");
  store.put(session, inSecond, "2"); // neither is replicated
  a.crash();
  store.failover(0);
  assert.throws(() => store.get(session, inFirst), LOST);
  assert.equal(store.get(session, inSecond), "2", "partition 1 did not fail over");
  assert.deepEqual([store.epochOf(0), store.epochOf(1)], [2, 1]);
});

test("an old leader comes back without its lost writes", () => {
  const { a, b } = onePartition();
  const store = new ReplicatedStore([[a, b]]);
  const session = new Session();
  store.put(session, "k", "1");
  store.replicate(10);
  store.put(session, "k", "lost-2");
  store.put(session, "k", "lost-3");
  store.put(session, "other", "lost-4");
  a.crash();
  assert.equal(store.failover(0).lostWrites, 3);
  a.restart();

  const fresh = new Session();
  assert.equal(store.get(fresh, "k"), "1");
  assert.equal(a.reads, 0, "a still holds lost writes: it must not answer");
  store.put(fresh, "k", "2");
  assert.equal(store.replicate(10), 1, "a is cut back to position 1 and then gets the new write");
  assert.equal(store.truncatedEntries(), 3);
  assert.equal(a.position, 2);
  assert.equal(a.get("k"), "2");
  assert.equal(a.get("other"), undefined, "the lost key is gone too");
  assert.equal(store.lag("a"), 0);
});

test("only writes that every later leader had survive a chain of failovers", () => {
  const { a, b, c, d } = onePartition();
  const store = new ReplicatedStore([[a, b, c, d]]);
  const sessions = Array.from({ length: 5 }, () => new Session());
  sessions.forEach((session, i) => store.put(session, "k", `v${i + 1}`));
  store.replicate(3); // b, c, d at 3
  c.crash();
  d.crash();
  store.replicate(10); // b at 5
  a.crash();
  assert.deepEqual(store.failover(0), failover("a", "b", 2, 0));
  const sixth = new Session();
  assert.equal(store.put(sixth, "k", "v6"), 6);
  b.crash();
  c.restart();
  assert.deepEqual(store.failover(0), failover("b", "c", 3, 3), "c only had 3 of b's 6 entries");

  assert.equal(store.get(sessions[2]!, "k"), "v3", "write 3 is in every later leader's log");
  assert.throws(() => store.get(sessions[3]!, "k"), LOST, "write 4 survived epoch 2 but not epoch 3");
  assert.throws(() => store.get(sixth, "k"), LOST);
  [a, b, d].forEach((node) => node.restart());
  assert.equal(store.put(new Session(), "k", "v7"), 4);
  store.replicate(10);
  assert.equal(store.truncatedEntries(), 2 + 3, "a drops 4 and 5, b drops 4, 5 and 6; d had nothing to drop");
  for (const node of [a, b, d]) {
    assert.equal(node.position, 4, node.name);
    assert.equal(node.get("k"), "v7", node.name);
  }
});

test("two stores share nothing", () => {
  const { a, b } = onePartition();
  const first = new ReplicatedStore([[a, b]]);
  const second = new ReplicatedStore([nodes("a", "b")]);
  first.put(new Session(), "k", "1");
  a.crash();
  first.failover(0);
  a.restart();
  first.replicate(10);
  const state = (store: ReplicatedStore) => [store.leaderOf(0), store.epochOf(0), store.truncatedEntries()];
  assert.deepEqual(state(first), ["b", 2, 1]);
  assert.deepEqual(state(second), ["a", 1, 0]);
});
