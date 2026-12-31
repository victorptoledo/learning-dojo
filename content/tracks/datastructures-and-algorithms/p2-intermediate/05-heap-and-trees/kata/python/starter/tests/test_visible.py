from heaps import largest
from min_heap import MinHeap
from tree_node import TreeNode
from trees import is_valid_bst, level_order


def test_the_heap_returns_items_in_order():
    heap = MinHeap[int]()
    for item in (5, 1, 3):
        heap.add(item)
    assert [heap.poll(), heap.poll(), heap.poll()] == [1, 3, 5]
    assert len(heap) == 0


def test_a_small_tree():
    #     2
    #    / \
    #   1   3
    root = TreeNode(2, TreeNode(1), TreeNode(3))
    assert is_valid_bst(root)
    assert level_order(root) == [[2], [1, 3]]
    assert largest([4, 9, 1, 7], 2) == [9, 7]
