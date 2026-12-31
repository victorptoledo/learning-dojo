from bisect import bisect_left

from hashing import hash64


class HashRing:
    """A consistent hash ring with virtual nodes (the Hash Ring kata, solved)."""

    def __init__(self, virtual_nodes: int) -> None:
        if virtual_nodes < 1:
            raise ValueError("at least one virtual node per node")
        self._virtual_nodes = virtual_nodes
        self._points: list[tuple[int, str]] = []
        self._nodes: set[str] = set()

    def add(self, node: str) -> None:
        if node not in self._nodes:
            self._nodes.add(node)
            self._points += [(hash64(f"{node}#{i}"), node) for i in range(self._virtual_nodes)]
            self._points.sort()

    def nodes_for(self, key: str, count: int) -> list[str]:
        """The owner and the next distinct nodes clockwise."""
        wanted = min(count, len(self._nodes))
        found: list[str] = []
        start = bisect_left(self._points, (hash64(key), ""))
        for _, node in self._points[start:] + self._points[:start]:
            if len(found) == wanted:
                break
            if node not in found:
                found.append(node)
        return found
