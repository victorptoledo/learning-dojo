import { TreeNode } from "./treeNode.ts";

// Trees can be very deep: do not recurse along a path.

/** Whether the values are strictly ascending from left to right. */
export function isValidBst(root: TreeNode | undefined): boolean {
  throw new Error("todo is valid bst");
}

/** The k-th smallest value of a BST, with k from 1. */
export function kthSmallest(root: TreeNode | undefined, k: number): number {
  throw new Error("todo kth smallest");
}

/** The values level by level, left to right. */
export function levelOrder(root: TreeNode | undefined): number[][] {
  throw new Error("todo level order");
}

/** The number of levels. */
export function height(root: TreeNode | undefined): number {
  throw new Error("todo height");
}

/** A balanced BST with these values. */
export function fromSorted(sorted: readonly number[]): TreeNode | undefined {
  throw new Error("todo from sorted");
}

/** The value of the deepest node of the BST above both values. */
export function lowestCommonAncestor(root: TreeNode, a: number, b: number): number {
  throw new Error("todo lowest common ancestor");
}
