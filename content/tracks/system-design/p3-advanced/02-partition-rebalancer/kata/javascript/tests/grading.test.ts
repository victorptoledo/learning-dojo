import assert from "node:assert/strict";
import { test } from "node:test";
import { hash64 } from "../hashing.ts";
import type { Move } from "../move.ts";
import { PartitionMap } from "../partitionMap.ts";

const move = (partition: number, from: string, to: string): Move => ({ partition, from, to });
const NOT_A_RANGE_ERROR = { name: "Error", message: /^(?!todo)/ };

function clusterOf(partitions: number, ...nodes: string[]): PartitionMap {
  const cluster = new PartitionMap(partitions);
  for (const node of nodes) cluster.addNode(node);
  return cluster;
}

function assertBalanced(cluster: PartitionMap, partitions: number): void {
  const assignment = cluster.assignment();
  const all = [...assignment.values()].flat().sort((a, b) => a - b);
  assert.deepEqual(all, Array.from({ length: partitions }, (_, p) => p), "every partition needs exactly one owner");
  for (const [node, parts] of assignment) {
    assert.deepEqual(parts, [...parts].sort((a, b) => a - b), "partitions are in ascending order");
    for (const p of parts) assert.equal(cluster.ownerOf(p), node);
  }
  const sizes = [...assignment.values()].map((parts) => parts.length);
  assert.ok(Math.max(...sizes) - Math.min(...sizes) <= 1, `unbalanced: ${sizes}`);
}

test("the worked example of the statement", () => {
  const cluster = new PartitionMap(6);
  assert.deepEqual(cluster.addNode("n1"), []);
  assert.deepEqual(cluster.addNode("n2"), [5, 4, 3].map((p) => move(p, "n1", "n2")));
  assert.deepEqual(cluster.addNode("n3"), [move(2, "n1", "n3"), move(5, "n2", "n3")]);
  assert.deepEqual([...cluster.assignment()], [["n1", [0, 1]], ["n2", [3, 4]], ["n3", [2, 5]]]);
  assert.deepEqual(cluster.removeNode("n2"), [move(3, "n2", "n1"), move(4, "n2", "n3")]);
  assert.deepEqual([...cluster.assignment().keys()], ["n1", "n3"]);
});

test("adding a node moves partitions only to it and as few as needed", () => {
  const cluster = new PartitionMap(256);
  for (let n = 1; n <= 12; n++) {
    const moves = cluster.addNode(`node-${n}`);
    assert.equal(moves.length, n === 1 ? 0 : Math.floor(256 / n));
    assert.ok(moves.every(({ from, to }) => to === `node-${n}` && from !== to));
    assertBalanced(cluster, 256);
  }
});

test("removing a node moves only its partitions", () => {
  const cluster = clusterOf(64, "n1", "n2", "n3", "n4", "n5");
  const before = cluster.assignment();
  const moves = cluster.removeNode("n3");
  assert.deepEqual(moves.map(({ partition }) => partition), before.get("n3"));
  assert.ok(moves.every(({ from }) => from === "n3"));
  const after = cluster.assignment();
  for (const node of ["n1", "n2", "n4", "n5"]) {
    assert.ok(before.get(node)!.every((p) => after.get(node)!.includes(p)), `${node} lost a partition`);
  }
  assertBalanced(cluster, 64);
});

test("keys keep their partition and move only with it", () => {
  const cluster = clusterOf(32, "a", "b");
  const keys = Array.from({ length: 2000 }, (_, i) => `user-${i}`);
  const before = keys.map((key) => cluster.nodeFor(key));
  const moved = new Set(cluster.addNode("c").map(({ partition }) => partition));
  keys.forEach((key, i) => {
    const partition = Number(hash64(key) % 32n);
    assert.equal(cluster.partitionFor(key), partition);
    assert.equal(cluster.nodeFor(key) !== before[i], moved.has(partition), key);
  });
});

test("any sequence of joins and leaves stays balanced", () => {
  let seed = 7;
  const chance = (n: number) => (seed = (seed * 48271) % 2147483647) % n;
  const cluster = new PartitionMap(100);
  const nodes: string[] = [];
  for (let step = 0; step < 200; step++) {
    if (nodes.length < 2 || (nodes.length < 12 && chance(2) === 0)) {
      nodes.push(`n${step}`);
      cluster.addNode(`n${step}`);
    } else {
      cluster.removeNode(nodes.splice(chance(nodes.length), 1)[0]!);
    }
    assertBalanced(cluster, 100);
  }
});

test("more nodes than partitions leave some nodes empty", () => {
  const cluster = clusterOf(2, "a", "b");
  assert.deepEqual(cluster.addNode("c"), []);
  assert.deepEqual(cluster.assignment().get("c"), []);
  assertBalanced(cluster, 2);
  assert.deepEqual(cluster.removeNode("c"), []);
});

test("changing the answer of assignment changes nothing", () => {
  const cluster = clusterOf(4, "a", "b");
  cluster.assignment().get("a")!.length = 0;
  assert.deepEqual([...cluster.assignment()], [["a", [0, 1]], ["b", [2, 3]]]);
});

test("invalid operations are refused", () => {
  assert.throws(() => new PartitionMap(0), RangeError);
  const cluster = new PartitionMap(8);
  assert.throws(() => cluster.ownerOf(0), NOT_A_RANGE_ERROR);
  cluster.addNode("a");
  assert.throws(() => cluster.addNode("a"), RangeError);
  assert.throws(() => cluster.removeNode("ghost"), RangeError);
  assert.throws(() => cluster.ownerOf(8), RangeError);
  assert.throws(() => cluster.ownerOf(-1), RangeError);
  assert.throws(() => cluster.removeNode("a"), NOT_A_RANGE_ERROR);
});
