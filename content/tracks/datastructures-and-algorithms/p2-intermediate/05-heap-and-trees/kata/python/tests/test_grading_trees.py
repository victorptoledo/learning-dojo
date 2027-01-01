import random

import pytest
from tree_node import TreeNode
from trees import (
    from_sorted,
    height,
    is_valid_bst,
    kth_smallest,
    level_order,
    lowest_common_ancestor,
)


def bst(values):
    """A plain BST with the values inserted in this order."""
    root = TreeNode(values[0])
    for value in values[1:]:
        node, side = root, "left" if value < root.val else "right"
        while getattr(node, side):
            node = getattr(node, side)
            side = "left" if value < node.val else "right"
        setattr(node, side, TreeNode(value))
    return root


def in_order(node):
    return [*in_order(node.left), node.val, *in_order(node.right)] if node else []


def test_valid_and_invalid_search_trees():
    assert is_valid_bst(None)
    assert is_valid_bst(bst(random.Random(13).sample(range(5_000), 500)))
    #     5
    #    / \
    #   3   8
    #    \
    #     6     ← 6 is greater than 5 but in its left subtree
    assert not is_valid_bst(TreeNode(5, TreeNode(3, None, TreeNode(6)), TreeNode(8)))
    assert not is_valid_bst(TreeNode(2, TreeNode(2))), "duplicates are not strictly smaller"
    assert not is_valid_bst(TreeNode(0, TreeNode(1))), "0 is a value like any other"


def path(root, value):
    nodes, node = [], root
    while node.val != value:
        nodes.append(node.val)
        node = node.left if value < node.val else node.right
    return [*nodes, value]


def test_kth_smallest_and_lowest_common_ancestor_on_random_trees():
    rng = random.Random(14)
    for _ in range(50):
        values = rng.sample(range(600), rng.randint(1, 60))
        root = bst(values)
        assert [kth_smallest(root, k + 1) for k in range(len(values))] == sorted(values)
        for k in (0, len(values) + 1):
            with pytest.raises(ValueError):
                kth_smallest(root, k)
        a, b = rng.choice(values), rng.choice(values)
        shared = [x for x, y in zip(path(root, a), path(root, b), strict=False) if x == y]
        assert lowest_common_ancestor(root, a, b) == shared[-1], (values, a, b)


def test_level_order_and_height():
    #       1
    #      / \
    #     2   3
    #    /     \
    #   4       5
    root = TreeNode(1, TreeNode(2, TreeNode(4)), TreeNode(3, None, TreeNode(5)))
    assert level_order(root) == [[1], [2, 3], [4, 5]]
    assert height(root) == 3
    assert level_order(None) == []
    assert height(None) == 0


def test_from_sorted_is_balanced_and_in_order():
    for size in range(201):
        values = list(range(0, 3 * size, 3))
        root = from_sorted(values)
        assert in_order(root) == values
        assert height(root) <= size.bit_length(), f"the height for {size} values"
        if size:
            assert root.val == values[(size - 1) // 2], "the middle is the root"


def test_deep_trees_do_not_overflow_the_stack():
    size = 200_000
    root = tail = TreeNode(0)
    for value in range(1, size):
        tail.right = TreeNode(value)
        tail = tail.right
    assert is_valid_bst(root)
    assert kth_smallest(root, size) == size - 1
    assert height(root) == size
    assert len(level_order(root)) == size
    assert lowest_common_ancestor(root, size - 2, size - 1) == size - 2
    tail.right = TreeNode(5)
    assert not is_valid_bst(root)
