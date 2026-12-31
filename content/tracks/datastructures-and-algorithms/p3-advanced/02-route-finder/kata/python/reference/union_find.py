class UnionFind:
    """Disjoint sets with path compression and union by size."""

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError("a negative number of elements")
        self._parent = list(range(n))
        self._size = [1] * n
        self._components = n

    @property
    def components(self) -> int:
        """The number of sets."""
        return self._components

    def find(self, x: int) -> int:
        """The representative of the set of x."""
        if x < 0:
            raise IndexError(f"no element {x}")
        parent = self._parent
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:  # second pass: point the whole path at the root
            parent[x], x = root, parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        """Merges two sets; False when they were one already."""
        large, small = self.find(a), self.find(b)
        if large == small:
            return False
        if self._size[large] < self._size[small]:
            large, small = small, large
        self._parent[small] = large
        self._size[large] += self._size[small]
        self._components -= 1
        return True

    def connected(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)

    def size(self, x: int) -> int:
        """The number of elements in the set of x."""
        return self._size[self.find(x)]
