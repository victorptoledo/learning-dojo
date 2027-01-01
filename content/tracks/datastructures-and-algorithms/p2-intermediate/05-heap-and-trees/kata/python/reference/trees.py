"""Binary tree problems. Trees can be very deep: do not recurse along a path."""

from collections.abc import Iterator, Sequence

from tree_node import TreeNode


def is_valid_bst(root: TreeNode | None) -> bool:
    """Whether the values are strictly ascending from left to right."""
    previous = None
    for value in _in_order(root):
        if previous is not None and value <= previous:
            return False
        previous = value
    return True


def kth_smallest(root: TreeNode | None, k: int) -> int:
    """The k-th smallest value of a BST, with k from 1."""
    if k < 1:
        raise ValueError("k starts at 1")
    for seen, value in enumerate(_in_order(root), start=1):
        if seen == k:
            return value
    raise ValueError(f"the tree has fewer than {k} values")


def level_order(root: TreeNode | None) -> list[list[int]]:
    """The values level by level, left to right."""
    levels = []
    level = [root] if root else []
    while level:
        levels.append([node.val for node in level])
        level = [child for node in level for child in (node.left, node.right) if child]
    return levels


def height(root: TreeNode | None) -> int:
    """The number of levels."""
    return len(level_order(root))


def from_sorted(values: Sequence[int]) -> TreeNode | None:
    """A balanced BST with these sorted values."""

    def build(lo: int, hi: int) -> TreeNode | None:  # only log n levels deep
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        return TreeNode(values[mid], build(lo, mid - 1), build(mid + 1, hi))

    return build(0, len(values) - 1)


def lowest_common_ancestor(root: TreeNode, a: int, b: int) -> int:
    """The value of the deepest node of the BST above both values."""
    low, high = sorted((a, b))
    node = root
    while not low <= node.val <= high:
        node = node.left if high < node.val else node.right
    return node.val


def _in_order(root: TreeNode | None) -> Iterator[int]:
    stack: list[TreeNode] = []
    node = root
    while node or stack:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        yield node.val
        node = node.right
