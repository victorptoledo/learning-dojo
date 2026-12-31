package routes

// UnionFind holds disjoint sets, with path compression and union by size.
type UnionFind struct {
	parent, size []int
	components   int
}

// NewUnionFind returns the elements 0 to n-1, each in its own set.
func NewUnionFind(n int) *UnionFind {
	u := &UnionFind{parent: make([]int, n), size: make([]int, n), components: n}
	for i := range n {
		u.parent[i], u.size[i] = i, 1
	}
	return u
}

// Components is the number of sets.
func (u *UnionFind) Components() int {
	return u.components
}

// Find returns the representative of the set of x.
func (u *UnionFind) Find(x int) int {
	root := x
	for u.parent[root] != root {
		root = u.parent[root]
	}
	for u.parent[x] != root { // second pass: point the whole path at the root
		u.parent[x], x = root, u.parent[x]
	}
	return root
}

// Union merges two sets; it returns false when they were one already.
func (u *UnionFind) Union(a, b int) bool {
	large, small := u.Find(a), u.Find(b)
	if large == small {
		return false
	}
	if u.size[large] < u.size[small] {
		large, small = small, large
	}
	u.parent[small] = large
	u.size[large] += u.size[small]
	u.components--
	return true
}

// Connected tells whether a and b are in the same set.
func (u *UnionFind) Connected(a, b int) bool {
	return u.Find(a) == u.Find(b)
}

// Size is the number of elements in the set of x.
func (u *UnionFind) Size(x int) int {
	return u.size[u.Find(x)]
}
