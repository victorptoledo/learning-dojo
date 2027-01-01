import heapq
from collections.abc import Iterator
from dataclasses import dataclass, field


@dataclass(slots=True, eq=False)
class _Node:
    children: dict[str, _Node] = field(default_factory=dict)
    frequency: int = 0  # 0 when no word ends here
    words: int = 0  # the distinct words in this subtree


class Autocomplete:
    """A trie of searched words with frequencies, prefix counts and suggestions."""

    def __init__(self) -> None:
        self._root = _Node()
        self._nodes = 0

    @property
    def node_count(self) -> int:
        """The number of nodes, not counting the root."""
        return self._nodes

    def __len__(self) -> int:
        """The number of distinct words."""
        return self._root.words

    def __contains__(self, word: str) -> bool:
        return self.frequency(word) > 0

    def add(self, word: str, times: int = 1) -> None:
        """Adds searches of the word."""
        _require_word(word)
        if times < 1:
            raise ValueError("a word is searched at least once")
        new = word not in self
        node = self._root
        node.words += new
        for character in word:
            child = node.children.get(character)
            if child is None:
                child = node.children[character] = _Node()
                self._nodes += 1
            node = child
            node.words += new
        node.frequency += times

    def frequency(self, word: str) -> int:
        """How often the word was added, 0 if it is absent."""
        node = self._walk(word)
        return node.frequency if node else 0

    def count_with_prefix(self, prefix: str) -> int:
        """The number of distinct words that start with the prefix."""
        node = self._walk(prefix)
        return node.words if node else 0

    def suggest(self, prefix: str, k: int) -> list[str]:
        """At most k words with the prefix, the most frequent first, then alphabetical."""
        if k < 0:
            raise ValueError("k cannot be negative")
        hits = self._words_below(prefix)
        return [word for _, word in heapq.nsmallest(k, hits)]  # smallest: the highest is negated

    def _words_below(self, prefix: str) -> Iterator[tuple[int, str]]:
        """The words that start with the prefix, each after its negated frequency."""
        start = self._walk(prefix)
        stack = [(start, prefix)] if start else []
        while stack:
            node, word = stack.pop()
            if node.frequency:
                yield -node.frequency, word
            stack += [(child, word + character) for character, child in node.children.items()]

    def remove(self, word: str) -> bool:
        """Removes the word and the nodes that only it needed; False if it was absent."""
        _require_word(word)
        if word not in self:
            return False
        node = self._root
        node.words -= 1
        for depth, character in enumerate(word):
            child = node.children[character]
            child.words -= 1
            if child.words == 0:  # from here on, the path led only to this word
                del node.children[character]
                self._nodes -= len(word) - depth
                return True
            node = child
        node.frequency = 0
        return True

    def _walk(self, text: str) -> _Node | None:
        node: _Node | None = self._root
        for character in text:
            node = node.children.get(character)
            if node is None:
                return None
        return node


def _require_word(word: str) -> None:
    if not word:
        raise ValueError("a word is required")
