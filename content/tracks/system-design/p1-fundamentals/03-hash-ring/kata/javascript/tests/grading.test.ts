import assert from "node:assert/strict";
import { test } from "node:test";
import { hash64 } from "../hashing.ts";
import { HashRing } from "../hashRing.ts";

const KEYS = Array.from({ length: 20_000 }, (_, i) => `key-${i}`);

function ringOf(virtualNodes: number, ...nodes: string[]): HashRing {
  const ring = new HashRing(virtualNodes);
  for (const node of nodes) {
    ring.add(node);
  }
  return ring;
}

const owners = (ring: HashRing): string[] => KEYS.map((key) => ring.nodeFor(key));

/** The nodes of a ring with one point each, in the order met from the key's point. */
function clockwise(key: string, nodes: string[]): string[] {
  const points = nodes.map((node) => ({ node, hash: hash64(`${node}#0`) }));
  points.sort((a, b) => (a.hash < b.hash ? -1 : 1));
  const h = hash64(key);
  return [...points.filter((p) => p.hash >= h), ...points.filter((p) => p.hash < h)].map((p) => p.node);
}

test("invalid rings and empty rings are refused", () => {
  assert.throws(() => new HashRing(0), RangeError);
  const ring = new HashRing(10);
  assert.throws(() => ring.nodeFor("k"), { name: "Error", message: /^(?!todo)/ });
  assert.throws(() => ring.add(" "), RangeError);
  assert.throws(() => ring.add(""), RangeError);
});

test("with one point per node the owner is the next point clockwise", () => {
  const ring = ringOf(1, "a", "b", "c");
  for (let i = 0; i < 200; i++) {
    assert.equal(ring.nodeFor(`k${i}`), clockwise(`k${i}`, ["a", "b", "c"])[0], `owner of k${i}`);
  }
});

test("the load is spread evenly with virtual nodes", () => {
  const counts = new Map<string, number>();
  for (const owner of owners(ringOf(200, "n1", "n2", "n3", "n4"))) {
    counts.set(owner, (counts.get(owner) ?? 0) + 1);
  }
  assert.equal(counts.size, 4);
  for (const [node, keys] of counts) {
    const share = keys / KEYS.length;
    assert.ok(share > 0.18 && share < 0.32, `${node} owns ${share}`);
  }
});

test("adding a node moves few keys and only to the new node", () => {
  const ring = ringOf(200, "n1", "n2", "n3");
  const before = owners(ring);
  ring.add("n4");
  const moved = owners(ring).filter((owner, i) => owner !== before[i]);
  assert.ok(moved.every((owner) => owner === "n4"), "keys moved between old nodes");
  const share = moved.length / KEYS.length;
  assert.ok(share > 0.15 && share < 0.35, `moved ${share}`);
});

test("removing a node moves only its own keys", () => {
  const ring = ringOf(200, "n1", "n2", "n3", "n4");
  const before = owners(ring);
  ring.remove("n2");
  owners(ring).forEach((owner, i) => {
    if (before[i] === "n2") {
      assert.notEqual(owner, "n2");
    } else {
      assert.equal(owner, before[i], `${KEYS[i]} should not move`);
    }
  });
  assert.deepEqual(ring.nodes(), ["n1", "n3", "n4"]);
});

test("adding twice and removing unknown nodes change nothing", () => {
  const ring = ringOf(100, "n2", "n1");
  const before = owners(ring);
  ring.add("n1");
  ring.remove("ghost");
  assert.deepEqual(owners(ring), before);
  ring.nodes().push("x");
  assert.deepEqual(ring.nodes(), ["n1", "n2"], "callers cannot change the ring through nodes()");
  ring.remove("n1");
  ring.remove("n2");
  assert.throws(() => ring.nodeFor("k"), Error);
});

test("replicas are the next distinct nodes clockwise", () => {
  const ring = ringOf(50, "n1", "n2", "n3", "n4", "n5");
  for (let i = 0; i < 500; i++) {
    const replicas = ring.nodesFor(`item-${i}`, 3);
    assert.equal(replicas.length, 3);
    assert.equal(new Set(replicas).size, 3, "replicas must be distinct");
    assert.equal(replicas[0], ring.nodeFor(`item-${i}`), "the owner comes first");
  }
  assert.equal(ring.nodesFor("x", 9).length, 5, "never more than the nodes there are");
  assert.deepEqual(ring.nodesFor("x", 0), []);
  assert.throws(() => ring.nodesFor("x", -1), RangeError);
});

test("replicas follow the ring order", () => {
  const ring = ringOf(1, "a", "b", "c", "d");
  for (let i = 0; i < 50; i++) {
    assert.deepEqual(ring.nodesFor(`key-${i}`, 3), clockwise(`key-${i}`, ["a", "b", "c", "d"]).slice(0, 3));
  }
});
