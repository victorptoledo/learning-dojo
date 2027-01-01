from dataclasses import dataclass


@dataclass(slots=True, eq=False)
class TreeNode:
    """A binary tree node."""

    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None
