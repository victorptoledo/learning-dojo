/** A binary tree node. */
export class TreeNode {
  val: number;
  left: TreeNode | undefined;
  right: TreeNode | undefined;

  constructor(val: number, left?: TreeNode, right?: TreeNode) {
    this.val = val;
    this.left = left;
    this.right = right;
  }
}
