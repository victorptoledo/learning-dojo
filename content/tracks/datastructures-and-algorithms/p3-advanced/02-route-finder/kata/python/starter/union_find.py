class UnionFind:
    """Disjoint sets with path compression and union by size."""

    def __init__(self, n: int) -> None:
        raise NotImplementedError("todo union find")

    @property
    def components(self) -> int:
        """The number of sets."""
        raise NotImplementedError("todo components")

    def find(self, x: int) -> int:
        """The representative of the set of x."""
        raise NotImplementedError("todo find")

    def union(self, a: int, b: int) -> bool:
        """Merges two sets; False when they were one already."""
        raise NotImplementedError("todo union")

    def connected(self, a: int, b: int) -> bool:
        raise NotImplementedError("todo connected")

    def size(self, x: int) -> int:
        """The number of elements in the set of x."""
        raise NotImplementedError("todo size")
