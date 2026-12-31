package flights

// unionFind holds disjoint sets that can grow, with path compression and union by size.
type unionFind struct {
	parent, size []int
	sets         int
}

func (u *unionFind) add() {
	u.parent = append(u.parent, len(u.parent))
	u.size = append(u.size, 1)
	u.sets++
}

func (u *unionFind) find(x int) int {
	root := x
	for u.parent[root] != root {
		root = u.parent[root]
	}
	for u.parent[x] != root {
		u.parent[x], x = root, u.parent[x]
	}
	return root
}

func (u *unionFind) union(a, b int) bool {
	large, small := u.find(a), u.find(b)
	if large == small {
		return false
	}
	if u.size[large] < u.size[small] {
		large, small = small, large
	}
	u.parent[small] = large
	u.size[large] += u.size[small]
	u.sets--
	return true
}
