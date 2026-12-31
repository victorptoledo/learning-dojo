package trees_test

import (
	"fmt"
	"math"
	"math/bits"
	"math/rand"
	"slices"
	"testing"

	"dojo/trees"
)

// leaf and tree build small trees.
func leaf(value int) *trees.Node { return &trees.Node{Val: value} }

func tree(value int, left, right *trees.Node) *trees.Node {
	return &trees.Node{Val: value, Left: left, Right: right}
}

// bst is a plain BST with the values inserted in this order.
func bst(values []int) *trees.Node {
	var root *trees.Node
	for _, value := range values {
		link := &root
		for *link != nil {
			if value < (*link).Val {
				link = &(*link).Left
			} else {
				link = &(*link).Right
			}
		}
		*link = leaf(value)
	}
	return root
}

func inOrder(node *trees.Node) []int {
	if node == nil {
		return nil
	}
	return slices.Concat(inOrder(node.Left), []int{node.Val}, inOrder(node.Right))
}

func TestValidAndInvalidSearchTrees(t *testing.T) {
	check(t, "IsValidBST(nil)", trees.IsValidBST(nil), true)
	check(t, "IsValidBST of a random BST", trees.IsValidBST(bst(rand.New(rand.NewSource(13)).Perm(500))), true)
	//     5
	//    / \
	//   3   8
	//    \
	//     6     ← 6 is greater than 5 but in its left subtree
	check(t, "IsValidBST with 6 under 3", trees.IsValidBST(tree(5, tree(3, nil, leaf(6)), leaf(8))), false)
	check(t, "IsValidBST with 2 under 2", trees.IsValidBST(tree(2, leaf(2), nil)), false)
	check(t, "IsValidBST of the extremes", trees.IsValidBST(tree(math.MinInt, nil, leaf(math.MaxInt))), true)
}

func path(root *trees.Node, value int) (values []int) {
	for node := root; ; {
		values = append(values, node.Val)
		switch {
		case value == node.Val:
			return values
		case value < node.Val:
			node = node.Left
		default:
			node = node.Right
		}
	}
}

func TestKthSmallestAndLowestCommonAncestorOnRandomTrees(t *testing.T) {
	random := rand.New(rand.NewSource(14))
	for range 50 {
		values := random.Perm(1 + random.Intn(60))
		root := bst(values)
		for want := range values {
			if got, err := trees.KthSmallest(root, want+1); err != nil || got != want {
				t.Fatalf("KthSmallest(%v, %d) = %d, %v; want %d", values, want+1, got, err, want)
			}
		}
		for _, k := range []int{0, len(values) + 1} {
			if got, err := trees.KthSmallest(root, k); err == nil {
				t.Errorf("KthSmallest of %d values with k = %d is %d, want an error", len(values), k, got)
			}
		}
		a, b := random.Intn(len(values)), random.Intn(len(values))
		pathA, pathB, want := path(root, a), path(root, b), 0
		for i := 0; i < min(len(pathA), len(pathB)) && pathA[i] == pathB[i]; i++ {
			want = pathA[i]
		}
		check(t, fmt.Sprintf("LowestCommonAncestor(%v, %d, %d)", values, a, b), trees.LowestCommonAncestor(root, a, b), want)
	}
}

func TestLevelOrderAndHeight(t *testing.T) {
	//       1
	//      / \
	//     2   3
	//    /     \
	//   4       5
	root := tree(1, tree(2, leaf(4), nil), tree(3, nil, leaf(5)))
	check(t, "LevelOrder", trees.LevelOrder(root), [][]int{{1}, {2, 3}, {4, 5}})
	check(t, "Height", trees.Height(root), 3)
	check(t, "the levels of nil", len(trees.LevelOrder(nil)), 0)
	check(t, "Height(nil)", trees.Height(nil), 0)
}

func TestFromSortedIsBalancedAndInOrder(t *testing.T) {
	for size := range 201 {
		values := make([]int, size)
		for i := range values {
			values[i] = 3 * i
		}
		root := trees.FromSorted(values)
		if got := inOrder(root); !slices.Equal(got, values) {
			t.Fatalf("FromSorted(%v) holds %v", values, got)
		}
		if height := trees.Height(root); height > bits.Len(uint(size)) {
			t.Errorf("the height is %d for %d values", height, size)
		}
		if size > 0 {
			check(t, "the root, which is the middle", root.Val, values[(size-1)/2])
		}
	}
}

func TestDeepTrees(t *testing.T) {
	const size = 200_000
	root := leaf(0)
	tail := root
	for value := 1; value < size; value++ {
		tail.Right = leaf(value)
		tail = tail.Right
	}
	within(t, limit, func() {
		check(t, "IsValidBST", trees.IsValidBST(root), true)
		last, _ := trees.KthSmallest(root, size)
		check(t, "KthSmallest", last, size-1)
		check(t, "Height", trees.Height(root), size)
		check(t, "the number of levels", len(trees.LevelOrder(root)), size)
		check(t, "LowestCommonAncestor", trees.LowestCommonAncestor(root, size-2, size-1), size-2)
		tail.Right = leaf(5)
		check(t, "IsValidBST with a 5 at the end", trees.IsValidBST(root), false)
	})
}
