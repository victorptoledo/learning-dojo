import assert from "node:assert/strict";
import { test } from "node:test";
import { PartitionMap } from "../partitionMap.ts";

test("the first node owns every partition", () => {
  const cluster = new PartitionMap(4);
  assert.deepEqual(cluster.addNode("n1"), []);
  assert.equal(cluster.ownerOf(3), "n1");
});

test("a second node takes half the partitions", () => {
  const cluster = new PartitionMap(4);
  cluster.addNode("n1");
  assert.deepEqual(cluster.addNode("n2"), [
    { partition: 3, from: "n1", to: "n2" },
    { partition: 2, from: "n1", to: "n2" },
  ]);
});
