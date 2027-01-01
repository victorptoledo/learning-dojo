class HashRing:
    """A consistent hash ring with virtual nodes."""

    def __init__(self, virtual_nodes: int) -> None:
        raise NotImplementedError("todo ring")

    def add(self, node: str) -> None:
        """Places the node at its virtual points. Adding it twice changes nothing."""
        raise NotImplementedError("todo add")

    def remove(self, node: str) -> None:
        """Removes the node's points; an unknown node is ignored."""
        raise NotImplementedError("todo remove")

    def nodes(self) -> list[str]:
        """The node names, sorted."""
        raise NotImplementedError("todo nodes")

    def node_for(self, key: str) -> str:
        """The first node at or after the key's point, wrapping around."""
        raise NotImplementedError("todo node for a key")

    def nodes_for(self, key: str, count: int) -> list[str]:
        """The owner and the next distinct nodes clockwise: the replicas of the key."""
        raise NotImplementedError("todo replicas of a key")
