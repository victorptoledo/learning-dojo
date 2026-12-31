from bisect import bisect_left

from hashing import hash64


class HashRing:
    """A consistent hash ring with virtual nodes."""

    def __init__(self, virtual_nodes: int) -> None:
        if virtual_nodes < 1:
            raise ValueError("at least one virtual node per node")
        self._virtual_nodes = virtual_nodes
        self._points: list[tuple[int, str]] = []  # always sorted
        self._nodes: set[str] = set()

    def add(self, node: str) -> None:
        """Places the node at its virtual points. Adding it twice changes nothing."""
        if not node or node.isspace():
            raise ValueError("a node needs a name")
        if node in self._nodes:
            return
        self._nodes.add(node)
        self._points.extend((hash64(f"{node}#{i}"), node) for i in range(self._virtual_nodes))
        self._points.sort()

    def remove(self, node: str) -> None:
        """Removes the node's points; an unknown node is ignored."""
        if node in self._nodes:
            self._nodes.remove(node)
            self._points = [point for point in self._points if point[1] != node]

    def nodes(self) -> list[str]:
        """The node names, sorted."""
        return sorted(self._nodes)

    def node_for(self, key: str) -> str:
        """The first node at or after the key's point, wrapping around."""
        if not self._points:
            raise RuntimeError("the ring has no nodes")
        return self._points[self._start(key)][1]

    def nodes_for(self, key: str, count: int) -> list[str]:
        """The owner and the next distinct nodes clockwise: the replicas of the key."""
        if count < 0:
            raise ValueError("count cannot be negative")
        wanted = min(count, len(self._nodes))
        found: list[str] = []
        start = self._start(key)
        for step in range(len(self._points)):
            if len(found) == wanted:
                break
            node = self._points[(start + step) % len(self._points)][1]
            if node not in found:
                found.append(node)
        return found

    def _start(self, key: str) -> int:
        index = bisect_left(self._points, (hash64(key), ""))
        return index if index < len(self._points) else 0
