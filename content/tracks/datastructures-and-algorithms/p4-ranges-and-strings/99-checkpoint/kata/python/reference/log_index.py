class _Counts:
    """A number per line, with a Fenwick tree of sums and a segment tree of the largest."""

    def __init__(self, values: list[int], capacity: int) -> None:
        self._values = values + [0] * (capacity - len(values))
        self._capacity = capacity  # a power of two
        self._sums = [0, *self._values]
        for i in range(1, capacity + 1):
            if (parent := i + (i & -i)) <= capacity:
                self._sums[parent] += self._sums[i]
        self._best = [0] * capacity + list(range(capacity))  # positions, the leaves last
        for i in range(capacity - 1, 0, -1):
            self._best[i] = self._better(self._best[2 * i], self._best[2 * i + 1])

    def grown(self) -> "_Counts":
        return _Counts(self._values, 2 * self._capacity)

    def _better(self, a: int, b: int) -> int:
        if self._values[a] == self._values[b]:
            return min(a, b)
        return a if self._values[a] > self._values[b] else b

    def set(self, line: int, value: int) -> None:
        delta = value - self._values[line]
        if delta == 0:
            return
        self._values[line] = value
        i = line + 1
        while i <= self._capacity:
            self._sums[i] += delta
            i += i & -i
        i = (line + self._capacity) // 2
        while i:
            self._best[i] = self._better(self._best[2 * i], self._best[2 * i + 1])
            i //= 2

    def prefix(self, lines: int) -> int:
        """The sum of the first lines."""
        total = 0
        while lines:
            total += self._sums[lines]
            lines &= lines - 1
        return total

    def reaching(self, target: int) -> int:
        """The first position whose running total reaches the target, or the capacity."""
        position, step = 0, self._capacity
        while step:
            if position + step <= self._capacity and self._sums[position + step] < target:
                position += step
                target -= self._sums[position]
            step //= 2
        return position

    def arg_max(self, start: int, stop: int) -> int:
        best = start
        low, high = start + self._capacity, stop + self._capacity
        while low < high:
            if low % 2:
                best = self._better(best, self._best[low])
                low += 1
            if high % 2:
                high -= 1
                best = self._better(best, self._best[high])
            low //= 2
            high //= 2
        return best


class _Matcher:
    """Counts the occurrences of one pattern, overlapping ones included, with KMP."""

    def __init__(self, pattern: str) -> None:
        self._pattern = pattern
        self._pi = [0] * len(pattern)
        k = 0
        for i in range(1, len(pattern)):
            while k and pattern[i] != pattern[k]:
                k = self._pi[k - 1]
            if pattern[i] == pattern[k]:
                k += 1
            self._pi[i] = k

    def count(self, line: str) -> int:
        pattern, pi = self._pattern, self._pi
        found = k = 0
        for c in line:
            while k and c != pattern[k]:
                k = pi[k - 1]
            if c == pattern[k]:
                k += 1
                if k == len(pattern):
                    found += 1
                    k = pi[k - 1]
        return found


class LogIndex:
    """An editable log that answers range questions about the patterns it watches."""

    def __init__(self) -> None:
        self._lines: list[str] = []
        self._capacity = 16
        self._matchers: dict[str, _Matcher] = {}
        self._counts: dict[str, _Counts] = {}

    def watch(self, pattern: str) -> None:
        """Starts counting a pattern, in the lines already there too."""
        if not pattern:
            raise ValueError("empty pattern")
        if pattern in self._matchers:
            return
        matcher = self._matchers[pattern] = _Matcher(pattern)
        self._counts[pattern] = _Counts([matcher.count(x) for x in self._lines], self._capacity)

    def append(self, line: str) -> int:
        """Adds a line at the end and returns its number, counting from 0."""
        _check_line(line)
        number = len(self._lines)
        if number == self._capacity:
            self._capacity *= 2
            self._counts = {pattern: c.grown() for pattern, c in self._counts.items()}
        self._lines.append(line)
        self._recount(number)
        return number

    def __len__(self) -> int:
        return len(self._lines)

    def __getitem__(self, number: int) -> str:
        """The text of a line."""
        self._check_number(number)
        return self._lines[number]

    def __setitem__(self, number: int, line: str) -> None:
        """Replaces the text of a line."""
        self._check_number(number)
        _check_line(line)
        self._lines[number] = line
        self._recount(number)

    def count(self, pattern: str, start: int, stop: int) -> int:
        """The occurrences of a watched pattern in the lines [start, stop)."""
        counts = self._watched(pattern)
        self._check_range(start, stop)
        return counts.prefix(stop) - counts.prefix(start)

    def first_line_with(self, pattern: str, start: int) -> int:
        """The first line at or after start that contains the pattern, or -1."""
        counts = self._watched(pattern)
        self._check_range(start, len(self))
        line = counts.reaching(counts.prefix(start) + 1)
        return line if line < len(self) else -1

    def busiest_line(self, pattern: str, start: int, stop: int) -> int:
        """The line of [start, stop) with the most occurrences, the first one on ties."""
        counts = self._watched(pattern)
        self._check_range(start, stop)
        if start == stop:
            raise ValueError("empty range")
        return counts.arg_max(start, stop)

    def _recount(self, number: int) -> None:
        for pattern, matcher in self._matchers.items():
            self._counts[pattern].set(number, matcher.count(self._lines[number]))

    def _watched(self, pattern: str) -> _Counts:
        if pattern not in self._counts:
            raise ValueError(f"not watched: {pattern!r}")
        return self._counts[pattern]

    def _check_number(self, number: int) -> None:
        if not 0 <= number < len(self):
            raise IndexError(f"no line {number} in a log of {len(self)} lines")

    def _check_range(self, start: int, stop: int) -> None:
        if not 0 <= start <= stop <= len(self):
            raise IndexError(f"bad range [{start}, {stop}) in a log of {len(self)} lines")


def _check_line(line: str) -> None:
    if "\n" in line:
        raise ValueError("a line cannot contain a line break")
