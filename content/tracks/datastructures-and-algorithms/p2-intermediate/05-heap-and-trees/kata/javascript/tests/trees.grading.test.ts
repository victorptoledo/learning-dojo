import assert from "node:assert/strict";
import { test } from "node:test";
import { TreeNode } from "../treeNode.ts";
import { fromSorted, height, isValidBst, kthSmallest, levelOrder, lowestCommonAncestor } from "../trees.ts";
import { seeded } from "./random.ts";

const ascending = (a: number, b: number) => a - b;

/** A plain BST with the values inserted in this order. */
function bst([first, ...rest]: number[]): TreeNode {
  const root = new TreeNode(first!);
  for (const value of rest) {
    let node = root;
    while (true) {
      const side = value < node.val ? "left" : "right";
      const next = node[side];
      if (!next) {
        node[side] = new TreeNode(value);
        break;
      }
      node = next;
    }
  }
  return root;
}

function distinct(random: (n: number) => number, count: number): number[] {
  const values = new Set<number>();
  while (values.size < count) values.add(random(count * 10));
  return [...values];
}

function inOrder(node: TreeNode | undefined): number[] {
  return node ? [...inOrder(node.left), node.val, ...inOrder(node.right)] : [];
}

test("valid and invalid search trees", () => {
  assert.equal(isValidBst(undefined), true);
  assert.equal(isValidBst(bst(distinct(seeded(13), 500))), true);
  //     5
  //    / \
  //   3   8
  //    \
  //     6     ← 6 is greater than 5 but in its left subtree
  const bad = new TreeNode(5, new TreeNode(3, undefined, new TreeNode(6)), new TreeNode(8));
  assert.equal(isValidBst(bad), false);
  assert.equal(isValidBst(new TreeNode(2, new TreeNode(2))), false, "duplicates are not strictly smaller");
  assert.equal(isValidBst(new TreeNode(0, new TreeNode(1))), false, "0 is a value like any other");
});

function path(root: TreeNode, value: number): number[] {
  const values: number[] = [];
  for (let node: TreeNode | undefined = root; node; node = value < node.val ? node.left : node.right) {
    values.push(node.val);
    if (node.val === value) break;
  }
  return values;
}

test("kthSmallest and lowestCommonAncestor on random trees", () => {
  const random = seeded(14);
  for (let round = 0; round < 50; round++) {
    const values = distinct(random, 1 + random(60));
    const root = bst(values);
    assert.deepEqual(values.map((_, i) => kthSmallest(root, i + 1)), values.toSorted(ascending));
    assert.throws(() => kthSmallest(root, 0), RangeError);
    assert.throws(() => kthSmallest(root, values.length + 1), RangeError);
    const [a, b] = [values[random(values.length)]!, values[random(values.length)]!];
    const other = path(root, b);
    const shared = path(root, a).filter((value, i) => value === other[i]);
    assert.equal(lowestCommonAncestor(root, a, b), shared.at(-1), `${values}: ${a} and ${b}`);
  }
});

test("levelOrder and height", () => {
  //       1
  //      / \
  //     2   3
  //    /     \
  //   4       5
  const root = new TreeNode(
    1, new TreeNode(2, new TreeNode(4)), new TreeNode(3, undefined, new TreeNode(5)));
  assert.deepEqual(levelOrder(root), [[1], [2, 3], [4, 5]]);
  assert.equal(height(root), 3);
  assert.deepEqual(levelOrder(undefined), []);
  assert.equal(height(undefined), 0);
});

test("fromSorted is balanced and in order", () => {
  for (let size = 0; size <= 200; size++) {
    const values = Array.from({ length: size }, (_, i) => 3 * i);
    const root = fromSorted(values);
    assert.deepEqual(inOrder(root), values);
    assert.ok(height(root) <= 32 - Math.clz32(size), `the height is ${height(root)} for ${size} values`);
    assert.equal(root?.val, values[(size - 1) >>> 1], "the middle is the root");
  }
});

test("deep trees do not overflow the stack", () => {
  const size = 200_000;
  const root = new TreeNode(0);
  let tail = root;
  for (let i = 1; i < size; i++) {
    tail.right = new TreeNode(i);
    tail = tail.right;
  }
  assert.equal(isValidBst(root), true);
  assert.equal(kthSmallest(root, size), size - 1);
  assert.equal(height(root), size);
  assert.equal(levelOrder(root).length, size);
  assert.equal(lowestCommonAncestor(root, size - 2, size - 1), size - 2);
  tail.right = new TreeNode(5);
  assert.equal(isValidBst(root), false);
});
