"""Binary tree problems. Trees can be very deep: do not recurse along a path."""

from collections.abc import Sequence

from tree_node import TreeNode


def is_valid_bst(root: TreeNode | None) -> bool:
    """Whether the values are strictly ascending from left to right."""
    raise NotImplementedError("todo is valid bst")


def kth_smallest(root: TreeNode | None, k: int) -> int:
    """The k-th smallest value of a BST, with k from 1."""
    raise NotImplementedError("todo kth smallest")


def level_order(root: TreeNode | None) -> list[list[int]]:
    """The values level by level, left to right."""
    raise NotImplementedError("todo level order")


def height(root: TreeNode | None) -> int:
    """The number of levels."""
    raise NotImplementedError("todo height")


def from_sorted(values: Sequence[int]) -> TreeNode | None:
    """A balanced BST with these sorted values."""
    raise NotImplementedError("todo from sorted")


def lowest_common_ancestor(root: TreeNode, a: int, b: int) -> int:
    """The value of the deepest node of the BST above both values."""
    raise NotImplementedError("todo lowest common ancestor")
