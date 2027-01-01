package routes

// UnionFind holds disjoint sets, with path compression and union by size.
type UnionFind struct{}

// NewUnionFind returns the elements 0 to n-1, each in its own set.
func NewUnionFind(n int) *UnionFind {
	panic("todo new union find")
}

// Components is the number of sets.
func (u *UnionFind) Components() int {
	panic("todo components")
}

// Find returns the representative of the set of x.
func (u *UnionFind) Find(x int) int {
	panic("todo find")
}

// Union merges two sets; it returns false when they were one already.
func (u *UnionFind) Union(a, b int) bool {
	panic("todo union")
}

// Connected tells whether a and b are in the same set.
func (u *UnionFind) Connected(a, b int) bool {
	panic("todo connected")
}

// Size is the number of elements in the set of x.
func (u *UnionFind) Size(x int) int {
	panic("todo size")
}
