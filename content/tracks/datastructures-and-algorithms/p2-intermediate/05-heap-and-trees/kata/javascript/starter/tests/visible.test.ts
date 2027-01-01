import assert from "node:assert/strict";
import { test } from "node:test";
import { largest } from "../heaps.ts";
import { MinHeap } from "../minHeap.ts";
import { TreeNode } from "../treeNode.ts";
import { isValidBst, levelOrder } from "../trees.ts";

test("the heap returns items in order", () => {
  const heap = new MinHeap<number>((a, b) => a - b);
  for (const item of [5, 1, 3]) heap.add(item);
  assert.deepEqual([heap.poll(), heap.poll(), heap.poll()], [1, 3, 5]);
  assert.equal(heap.size, 0);
});

test("a small tree", () => {
  //     2
  //    / \
  //   1   3
  const root = new TreeNode(2, new TreeNode(1), new TreeNode(3));
  assert.equal(isValidBst(root), true);
  assert.deepEqual(levelOrder(root), [[2], [1, 3]]);
  assert.deepEqual(largest([4, 9, 1, 7], 2), [9, 7]);
});
