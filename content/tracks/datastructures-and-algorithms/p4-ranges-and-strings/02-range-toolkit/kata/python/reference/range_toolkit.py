"""Range queries: a difference array, a Fenwick tree, a sparse table and a segment tree."""

from collections.abc import Iterable
from itertools import accumulate


def apply_range_adds(n: int, updates: Iterable[tuple[int, int, int]]) -> list[int]:
    """n zeros after adding each update (lo, hi, delta) to the positions of [lo, hi)."""
    if n < 0:
        raise ValueError(f"negative size {n}")
    differences = [0] * (n + 1)
    for lo, hi, delta in updates:
        _check_range(lo, hi, n)
        differences[lo] += delta
        differences[hi] -= delta
    return list(accumulate(differences[:n]))


class Fenwick:
    """Changes of one value and sums of a range in O(log n), and a search by prefix."""

    def __init__(self, values: Iterable[int]) -> None:
        self._values = list(values)
        self._negatives = sum(value < 0 for value in self._values)
        self._tree = [0, *self._values]  # 1-based
        for i in range(1, len(self._tree)):
            parent = i + (i & -i)
            if parent < len(self._tree):
                self._tree[parent] += self._tree[i]

    def __len__(self) -> int:
        return len(self._values)

    def __getitem__(self, index: int) -> int:
        _check_index(index, len(self))
        return self._values[index]

    def __setitem__(self, index: int, value: int) -> None:
        delta = value - self[index]
        self._negatives += (value < 0) - (self._values[index] < 0)
        self._values[index] = value
        i = index + 1
        while i < len(self._tree):
            self._tree[i] += delta
            i += i & -i

    def add(self, index: int, delta: int) -> None:
        self[index] += delta

    def sum(self, lo: int, hi: int) -> int:
        """The sum of the values in [lo, hi)."""
        _check_range(lo, hi, len(self))
        return self._prefix(hi) - self._prefix(lo)

    def first_reaching(self, target: int) -> int:
        """The smallest p such that the values of [0, p] add up to the target, or -1."""
        if target < 1:
            raise ValueError(f"the target must be positive: {target}")
        if self._negatives:
            raise RuntimeError("a negative value breaks the search by prefix")
        position = 0  # how many values are known to add up to less than the target
        step = 1 << len(self).bit_length()
        while step := step // 2:
            following = position + step
            if following <= len(self) and self._tree[following] < target:
                position = following
                target -= self._tree[following]
        return position if position < len(self) else -1

    def _prefix(self, count: int) -> int:
        total = 0
        while count:
            total += self._tree[count]
            count -= count & -count
        return total


class SparseMin:
    """The minimum of a range of fixed values in O(1)."""

    def __init__(self, values: Iterable[int]) -> None:
        self._table = [list(values)]  # table[k][i]: the minimum of the 2^k values from i
        width = 1
        while 2 * width <= len(self._table[0]):
            level = self._table[-1]
            self._table.append(list(map(min, level, level[width:])))
            width *= 2

    def min(self, lo: int, hi: int) -> int:
        """The minimum of [lo, hi), which cannot be empty."""
        _check_range(lo, hi, len(self._table[0]))
        _check_not_empty(lo, hi)
        k = (hi - lo).bit_length() - 1
        return min(self._table[k][lo], self._table[k][hi - (1 << k)])


class MaxTree:
    """Changes of one value, and the maximum of a range and its first position, in O(log n)."""

    def __init__(self, values: Iterable[int]) -> None:
        self._values = list(values)
        n = len(self._values)
        self._best = [0] * n + list(range(n))  # the position of the maximum of each node
        for node in range(n - 1, 0, -1):
            self._update(node)

    def __setitem__(self, index: int, value: int) -> None:
        _check_index(index, len(self._values))
        self._values[index] = value
        node = (index + len(self._values)) // 2
        while node:
            self._update(node)
            node //= 2

    def max(self, lo: int, hi: int) -> int:
        """The maximum of [lo, hi), which cannot be empty."""
        return self._values[self.arg_max(lo, hi)]

    def arg_max(self, lo: int, hi: int) -> int:
        """The first position of the maximum of [lo, hi)."""
        n = len(self._values)
        _check_range(lo, hi, n)
        _check_not_empty(lo, hi)
        best = lo
        low, high = lo + n, hi + n
        while low < high:
            if low % 2:
                best = self._better(best, self._best[low])
                low += 1
            if high % 2:
                high -= 1
                best = self._better(best, self._best[high])
            low, high = low // 2, high // 2
        return best

    def _update(self, node: int) -> None:
        self._best[node] = self._better(self._best[2 * node], self._best[2 * node + 1])

    def _better(self, a: int, b: int) -> int:
        x, y = self._values[a], self._values[b]
        if x == y:
            return min(a, b)
        return a if x > y else b


def _check_index(index: int, n: int) -> None:
    if not 0 <= index < n:
        raise IndexError(f"no position {index} in {n} values")


def _check_range(lo: int, hi: int, n: int) -> None:
    if not 0 <= lo <= hi <= n:
        raise IndexError(f"bad range [{lo}, {hi}) of {n} values")


def _check_not_empty(lo: int, hi: int) -> None:
    if lo == hi:
        raise ValueError(f"the range [{lo}, {hi}) is empty")
