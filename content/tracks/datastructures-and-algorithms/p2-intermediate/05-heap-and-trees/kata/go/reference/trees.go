package trees

import (
	"fmt"
	"iter"
)

// IsValidBST tells whether the values are strictly ascending from left to right.
func IsValidBST(root *Node) bool {
	first, previous := true, 0
	for value := range inOrder(root) {
		if !first && value <= previous {
			return false
		}
		first, previous = false, value
	}
	return true
}

// KthSmallest is the k-th smallest value of a BST, with k from 1.
func KthSmallest(root *Node, k int) (int, error) {
	seen := 0
	for value := range inOrder(root) {
		seen++
		if seen == k {
			return value, nil
		}
	}
	return 0, fmt.Errorf("the tree has no value number %d", k)
}

// LevelOrder returns the values level by level, left to right.
func LevelOrder(root *Node) [][]int {
	var levels [][]int
	var level []*Node
	if root != nil {
		level = append(level, root)
	}
	for len(level) > 0 {
		var values []int
		var next []*Node
		for _, node := range level {
			values = append(values, node.Val)
			if node.Left != nil {
				next = append(next, node.Left)
			}
			if node.Right != nil {
				next = append(next, node.Right)
			}
		}
		levels = append(levels, values)
		level = next
	}
	return levels
}

// Height is the number of levels.
func Height(root *Node) int {
	return len(LevelOrder(root))
}

// FromSorted returns a balanced BST with these values.
func FromSorted(sorted []int) *Node {
	if len(sorted) == 0 {
		return nil
	}
	mid := (len(sorted) - 1) / 2
	return &Node{sorted[mid], FromSorted(sorted[:mid]), FromSorted(sorted[mid+1:])}
}

// LowestCommonAncestor is the value of the deepest node of the BST above both values.
func LowestCommonAncestor(root *Node, a, b int) int {
	node := root
	for {
		switch {
		case max(a, b) < node.Val:
			node = node.Left
		case min(a, b) > node.Val:
			node = node.Right
		default:
			return node.Val
		}
	}
}

func inOrder(root *Node) iter.Seq[int] {
	return func(yield func(int) bool) {
		var stack []*Node
		node := root
		for node != nil || len(stack) > 0 {
			for ; node != nil; node = node.Left {
				stack = append(stack, node)
			}
			node = stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			if !yield(node.Val) {
				return
			}
			node = node.Right
		}
	}
}
