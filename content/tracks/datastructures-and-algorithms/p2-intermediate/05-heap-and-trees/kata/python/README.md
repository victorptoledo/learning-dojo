# Heap and Trees (Python)

Two parts: a binary **min-heap** you write yourself, and a few classic **binary tree**
problems, some on binary search trees.

## Part 1: `MinHeap<T>`

A binary heap stored in an array: the children of index `i` are `2i + 1` and `2i + 2`, its
parent is `(i - 1) / 2`, and no child comes before its parent. `less(a, b)` says whether `a`
comes before `b`; by default it is `operator.lt`. Do not use `heapq` (a `list` for the storage
is fine).

| Method | Does | Cost |
| --- | --- | --- |
| `MinHeap(less)` | an empty heap | |
| `MinHeap.heapify(items, less)` | a heap of all the items, built **bottom-up** | O(n) |
| `add(item)` | appends, then sifts up | O(log n) |
| `peek()` | the smallest item | O(1) |
| `poll()` | removes the smallest: moves the last item to the root, then sifts down | O(log n) |
| `len(heap)` | the number of items | O(1) |

`peek` and `poll` on an empty heap raise `IndexError`.

**Bottom-up heapify** sifts down every non-leaf, from the last one (`n / 2 - 1`) to the root.
Most nodes are near the bottom and sift only a little, so the total is O(n), not O(n log n).
The hidden tests count the comparisons: building a heap of 100,000 items must use fewer than
300,000.

## Part 2: `heaps.py`

- `largest(values, k)`: the `k` largest values, largest first. Keep a min-heap of at most `k`
  values: a new value replaces the smallest of them when it is bigger. O(n log k). `k` can be 0
  or larger than the list.
- `merge_sorted(lists)`: merge sorted lists into one sorted list. Keep a heap of one cursor per
  list, ordered by its current value. O(N log k) for N values in k lists.

## Part 3: `trees.py`

`TreeNode` (given) has a `val` and `left` / `right` children, which are `None` when missing.
Trees in the hidden tests can be **200,000 levels deep** (keys inserted in sorted order into a
plain BST), so recursion would hit Python's recursion limit: use an explicit stack (a `list`)
or a queue (`collections.deque`).

| Method | Returns |
| --- | --- |
| `is_valid_bst(root)` | whether every node is strictly greater than all of its left subtree and strictly smaller than all of its right subtree; `None` is valid |
| `kth_smallest(root, k)` | the k-th smallest value of a BST (k from 1); out of range raises `ValueError` |
| `level_order(root)` | the values level by level, left to right: `[[1], [2, 3], [4]]` |
| `height(root)` | the number of levels; `None` has height 0 |
| `from_sorted(values)` | a **balanced** BST with these sorted values: the middle (index `(lo + hi) // 2`, the left one of two) is the root, recursively; height at most ⌊log₂ n⌋ + 1 |
| `lowest_common_ancestor(root, a, b)` | the value of the deepest node of the BST that has both `a` and `b` in its subtree (a node counts as its own descendant); both values are in the tree |

> Tip: an in-order traversal of a BST visits the values in ascending order. With an explicit
> stack: go left as far as you can pushing nodes, pop one (that is the next value), then move
> to its right child and repeat. Both `is_valid_bst` and `kth_smallest` are that loop.
