from collections.abc import Iterator

MIN_CAPACITY = 4


class DynamicArray[T]:
    """A growable array over a block of slots: doubles when full, halves at a quarter full."""

    def __init__(self) -> None:
        self._slots: list[T | None] = [None] * MIN_CAPACITY
        self._size = 0

    def __len__(self) -> int:
        return self._size

    @property
    def capacity(self) -> int:
        """The number of slots, used or not."""
        return len(self._slots)

    def __iter__(self) -> Iterator[T]:
        return (self._slots[i] for i in range(self._size))

    def __getitem__(self, index: int) -> T:
        self._check(index, self._size)
        return self._slots[index]

    def __setitem__(self, index: int, value: T) -> None:
        self._check(index, self._size)
        self._slots[index] = value

    def append(self, value: T) -> None:
        """Adds a value at the end."""
        if self._size == len(self._slots):
            self._resize(self._size * 2)
        self._slots[self._size] = value
        self._size += 1

    def insert(self, index: int, value: T) -> None:
        """Adds a value before the element at index, and shifts the rest right."""
        self._check(index, self._size + 1)
        size, self._size = self._size, self._size + 1
        if size == len(self._slots):
            self._resize(size * 2)
        self._slots[index + 1 : size + 1] = self._slots[index:size]
        self._slots[index] = value

    def pop(self, index: int | None = None) -> T:
        """Removes and returns the element at index, or the last one."""
        if index is None:
            index = self._size - 1
        self._check(index, self._size)
        value = self._slots[index]
        self._size -= 1
        if index < self._size:
            self._slots[index : self._size] = self._slots[index + 1 : self._size + 1]
        self._slots[self._size] = None  # do not keep the object alive
        if len(self._slots) > MIN_CAPACITY and self._size <= len(self._slots) // 4:
            self._resize(len(self._slots) // 2)
        return value

    def _resize(self, capacity: int) -> None:
        slots: list[T | None] = [None] * capacity
        used = min(self._size, len(self._slots))
        slots[:used] = self._slots[:used]
        self._slots = slots

    @staticmethod
    def _check(index: int, end: int) -> None:
        if not 0 <= index < end:
            raise IndexError(f"index {index} is not in 0..{end - 1}")
