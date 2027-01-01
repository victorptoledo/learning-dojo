import assert from "node:assert/strict";
import { test } from "node:test";
import { Node } from "../node.ts";
import { ReplicatedStore } from "../replicatedStore.ts";
import { Session } from "../session.ts";

test("you read your own write even before it is replicated", () => {
  const leader = new Node("a1");
  const store = new ReplicatedStore([[leader, new Node("a2"), new Node("a3")]]);
  const ada = new Session();
  assert.equal(store.put(ada, "profile:ada", "v1"), 1);
  assert.equal(store.get(ada, "profile:ada"), "v1", "the followers are behind: ask the leader");
  assert.equal(store.get(new Session(), "profile:ada"), undefined, "a new session may read a stale follower");
  assert.equal(store.lag("a2"), 1);

  assert.equal(store.replicate(10), 2, "one entry to each follower");
  assert.equal(store.lag("a2"), 0);
  const leaderReads = leader.reads;
  assert.equal(store.get(ada, "profile:ada"), "v1");
  assert.equal(leader.reads, leaderReads, "a caught-up follower answers now");
});

test("failover promotes the most advanced follower and reports what was lost", () => {
  const [leader, f1, f2] = [new Node("a1"), new Node("a2"), new Node("a3")] as const;
  const store = new ReplicatedStore([[leader, f1, f2]]);
  const session = new Session();
  store.put(session, "k", "1");
  store.put(session, "k", "2");
  store.replicate(1); // a2 and a3 at 1
  f1.crash();
  store.replicate(1); // a3 at 2
  store.put(session, "k", "3"); // only the leader has 3
  f1.restart();
  leader.crash();

  const failover = { partition: 0, oldLeader: "a1", newLeader: "a3", epoch: 2, lostWrites: 1 };
  assert.deepEqual(store.failover(0), failover);
  assert.equal(store.leaderOf(0), "a3");
  assert.throws(() => store.get(session, "k"), { name: "LostWriteError" }, "write 3 is gone");
  store.replicate(10); // a2 catches up from the new leader
  assert.equal(store.get(new Session(), "k"), "2");
});
