from dataclasses import dataclass

INITIAL_BUCKETS = 16


@dataclass(slots=True)
class _Entry[K, V]:
    key: K
    value: V
    next: _Entry[K, V] | None


class ChainedHashMap[K, V]:
    """A hash map with separate chaining, power-of-two buckets and a load factor of 0.75."""

    def __init__(self) -> None:
        self._buckets: list[_Entry[K, V] | None] = [None] * INITIAL_BUCKETS
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: K) -> bool:
        return self._find(key) is not None

    def get(self, key: K) -> V | None:
        """The value, or None when the key is missing."""
        entry = self._find(key)
        return None if entry is None else entry.value

    def put(self, key: K, value: V) -> V | None:
        """Adds or replaces, and returns the previous value."""
        entry = self._find(key)
        if entry is not None:
            old, entry.value = entry.value, value
            return old
        index = self._index(key)
        self._buckets[index] = _Entry(key, value, self._buckets[index])
        self._size += 1
        if self._size > len(self._buckets) * 0.75:
            self._grow()
        return None

    def remove(self, key: K) -> V | None:
        """Removes the key and returns the value it had."""
        found = self._find(key)
        if found is None:
            return None
        index = self._index(key)
        entry = self._buckets[index]
        if entry is found:
            self._buckets[index] = found.next
        else:
            while entry.next is not found:
                entry = entry.next
            entry.next = found.next
        self._size -= 1
        return found.value

    def bucket_count(self) -> int:
        return len(self._buckets)

    def longest_chain(self) -> int:
        """The number of entries in the longest bucket."""
        return max(sum(1 for _ in self._chain(head)) for head in self._buckets)

    def keys(self) -> list[K]:
        """All keys, in any order."""
        return [entry.key for head in self._buckets for entry in self._chain(head)]

    def _index(self, key: K) -> int:
        h = hash(key)
        return (h ^ (h >> 16)) & (len(self._buckets) - 1)

    def _find(self, key: K) -> _Entry[K, V] | None:
        if key is None:
            raise ValueError("a key cannot be None")
        entry = self._buckets[self._index(key)]
        while entry is not None and entry.key != key:
            entry = entry.next
        return entry

    @staticmethod
    def _chain(head: _Entry[K, V] | None):
        while head is not None:
            yield head
            head = head.next

    def _grow(self) -> None:
        old = self._buckets
        self._buckets = [None] * (len(old) * 2)
        for entry in old:
            while entry is not None:
                following = entry.next
                index = self._index(entry.key)
                entry.next = self._buckets[index]
                self._buckets[index] = entry
                entry = following
