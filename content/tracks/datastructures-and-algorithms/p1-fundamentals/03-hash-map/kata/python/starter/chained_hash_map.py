class ChainedHashMap[K, V]:
    """A hash map with separate chaining, power-of-two buckets and a load factor of 0.75."""

    def __init__(self) -> None:
        raise NotImplementedError("todo chained hash map")

    def __len__(self) -> int:
        raise NotImplementedError("todo len")

    def __contains__(self, key: K) -> bool:
        raise NotImplementedError("todo contains")

    def get(self, key: K) -> V | None:
        """The value, or None when the key is missing."""
        raise NotImplementedError("todo get")

    def put(self, key: K, value: V) -> V | None:
        """Adds or replaces, and returns the previous value."""
        raise NotImplementedError("todo put")

    def remove(self, key: K) -> V | None:
        """Removes the key and returns the value it had."""
        raise NotImplementedError("todo remove")

    def bucket_count(self) -> int:
        raise NotImplementedError("todo bucket count")

    def longest_chain(self) -> int:
        """The number of entries in the longest bucket."""
        raise NotImplementedError("todo longest chain")

    def keys(self) -> list[K]:
        """All keys, in any order."""
        raise NotImplementedError("todo keys")
