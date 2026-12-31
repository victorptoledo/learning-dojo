# Heap and Trees (Go)

Two parts: a binary **min-heap** you write yourself, and a few classic **binary tree**
problems, some on binary search trees.

## Part 1: `MinHeap<T>`

A binary heap stored in an array: the children of index `i` are `2i + 1` and `2i + 2`, its
parent is `(i - 1) / 2`, and every parent is `<=` its children under the comparison (a
`func(a, b T) int`, as for `slices.SortFunc`). Do not use `container/heap` (a slice for the
storage is fine).

| Method | Does | Cost |
| --- | --- | --- |
| `NewHeap(compare)` | an empty heap | |
| `Heapify(items, compare)` | a heap of all the items, built **bottom-up** | O(n) |
| `Add(item)` | appends, then sifts up | O(log n) |
| `Peek()` | the smallest item | O(1) |
| `Poll()` | removes the smallest: moves the last item to the root, then sifts down | O(log n) |
| `Len()` | the number of items | O(1) |

`Peek` and `Poll` also return a `bool`: on an empty heap it is `false`. `Heapify` must not
change the slice it receives.

**Bottom-up heapify** sifts down every non-leaf, from the last one (`n / 2 - 1`) to the root.
Most nodes are near the bottom and sift only a little, so the total is O(n), not O(n log n).
The hidden tests count the comparisons: building a heap of 100,000 items must use fewer than
300,000.

## Part 2: `heaps.go`

- `Largest(values, k)`: the `k` largest values, largest first. Keep a min-heap of at most `k`
  values: a new value replaces the smallest of them when it is bigger. O(n log k). `k` can be 0
  or larger than the slice.
- `MergeSorted(lists)`: merge sorted slices into one sorted slice. Keep a heap of one cursor
  per slice, ordered by its current value. O(N log k) for N values in k slices.

## Part 3: `trees.go`

`Node` (given) has an `int` `Val` and `Left` / `Right` children, which are `nil` when missing.
Trees in the hidden tests are **200,000 levels deep** (keys inserted in sorted order into a
plain BST). Go would survive the recursion, because it grows the stack as needed, but most
languages do not: practise the version with an explicit stack (a slice) or a queue.

| Method | Returns |
| --- | --- |
| `IsValidBST(root)` | whether every node is strictly greater than all of its left subtree and strictly smaller than all of its right subtree; `nil` is valid |
| `KthSmallest(root, k)` | the k-th smallest value of a BST (k from 1); the second result is an error when k is out of range |
| `LevelOrder(root)` | the values level by level, left to right: `[[1], [2, 3], [4]]` |
| `Height(root)` | the number of levels; `nil` has height 0 |
| `FromSorted(sorted)` | a **balanced** BST with these values: the middle (index `(lo + hi) / 2`, the left one of two) is the root, recursively; height at most ⌊log₂ n⌋ + 1 |
| `LowestCommonAncestor(root, a, b)` | the value of the deepest node of the BST that has both `a` and `b` in its subtree (a node counts as its own descendant); both values are in the tree |

> Tip: an in-order traversal of a BST visits the values in ascending order. With an explicit
> stack: go left as far as you can pushing nodes, pop one (that is the next value), then move
> to its right child and repeat. Both `isValidBst` and `KthSmallest` are that loop.
