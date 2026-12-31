import { TreeNode } from "./treeNode.ts";

// Trees can be very deep: do not recurse along a path.

/** Whether the values are strictly ascending from left to right. */
export function isValidBst(root: TreeNode | undefined): boolean {
  let previous = -Infinity;
  for (const value of inOrder(root)) {
    if (value <= previous) {
      return false;
    }
    previous = value;
  }
  return true;
}

/** The k-th smallest value of a BST, with k from 1. */
export function kthSmallest(root: TreeNode | undefined, k: number): number {
  let left = k;
  for (const value of inOrder(root)) {
    left--;
    if (left === 0) {
      return value;
    }
  }
  throw new RangeError(`the tree has no value number ${k}`);
}

/** The values level by level, left to right. */
export function levelOrder(root: TreeNode | undefined): number[][] {
  const levels: number[][] = [];
  let level = root ? [root] : [];
  while (level.length > 0) {
    levels.push(level.map((node) => node.val));
    level = level.flatMap((node) => [node.left, node.right]).filter((node) => node !== undefined);
  }
  return levels;
}

/** The number of levels. */
export function height(root: TreeNode | undefined): number {
  return levelOrder(root).length;
}

/** A balanced BST with these values. */
export function fromSorted(sorted: readonly number[]): TreeNode | undefined {
  function build(lo: number, hi: number): TreeNode | undefined { // only log n levels deep
    if (lo > hi) {
      return undefined;
    }
    const mid = (lo + hi) >>> 1;
    return new TreeNode(sorted[mid]!, build(lo, mid - 1), build(mid + 1, hi));
  }
  return build(0, sorted.length - 1);
}

/** The value of the deepest node of the BST above both values. */
export function lowestCommonAncestor(root: TreeNode, a: number, b: number): number {
  let node: TreeNode | undefined = root;
  while (node) {
    if (Math.max(a, b) < node.val) {
      node = node.left;
    } else if (Math.min(a, b) > node.val) {
      node = node.right;
    } else {
      return node.val;
    }
  }
  throw new RangeError("the values are not in the tree");
}

function* inOrder(root: TreeNode | undefined): Generator<number> {
  const stack: TreeNode[] = [];
  let node = root;
  while (true) {
    for (; node; node = node.left) {
      stack.push(node);
    }
    const next = stack.pop();
    if (!next) {
      return;
    }
    yield next.val;
    node = next.right;
  }
}
