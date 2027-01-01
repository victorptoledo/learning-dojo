from collections.abc import Iterator

MIN_CAPACITY = 4


class DynamicArray[T]:
    """A growable array over a block of slots: doubles when full, halves at a quarter full."""

    def __init__(self) -> None:
        raise NotImplementedError("todo dynamic array")

    def __len__(self) -> int:
        raise NotImplementedError("todo len")

    @property
    def capacity(self) -> int:
        """The number of slots, used or not."""
        raise NotImplementedError("todo capacity")

    def __iter__(self) -> Iterator[T]:
        raise NotImplementedError("todo iteration")

    def __getitem__(self, index: int) -> T:
        raise NotImplementedError("todo read an element")

    def __setitem__(self, index: int, value: T) -> None:
        raise NotImplementedError("todo replace an element")

    def append(self, value: T) -> None:
        """Adds a value at the end."""
        raise NotImplementedError("todo append")

    def insert(self, index: int, value: T) -> None:
        """Adds a value before the element at index, and shifts the rest right."""
        raise NotImplementedError("todo insert")

    def pop(self, index: int | None = None) -> T:
        """Removes and returns the element at index, or the last one."""
        raise NotImplementedError("todo pop")
