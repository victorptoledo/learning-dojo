package trees_test

import (
	"cmp"
	"reflect"
	"testing"

	"dojo/trees"
)

func check(t *testing.T, call string, got, want any) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %v, want %v", call, got, want)
	}
}

func TestTheHeapReturnsItemsInOrder(t *testing.T) {
	h := trees.NewHeap(cmp.Compare[int])
	for _, item := range []int{5, 1, 3} {
		h.Add(item)
	}
	for _, want := range []int{1, 3, 5} {
		item, _ := h.Poll()
		check(t, "Poll", item, want)
	}
	check(t, "Len", h.Len(), 0)
}

func TestASmallTree(t *testing.T) {
	//     2
	//    / \
	//   1   3
	root := &trees.Node{Val: 2, Left: &trees.Node{Val: 1}, Right: &trees.Node{Val: 3}}
	check(t, "IsValidBST", trees.IsValidBST(root), true)
	check(t, "LevelOrder", trees.LevelOrder(root), [][]int{{2}, {1, 3}})
	check(t, "Largest", trees.Largest([]int{4, 9, 1, 7}, 2), []int{9, 7})
}
