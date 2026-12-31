class Autocomplete:
    """A trie of searched words with frequencies, prefix counts and suggestions."""

    def __init__(self) -> None:
        raise NotImplementedError("todo autocomplete")

    @property
    def node_count(self) -> int:
        """The number of nodes, not counting the root."""
        raise NotImplementedError("todo node count")

    def __len__(self) -> int:
        """The number of distinct words."""
        raise NotImplementedError("todo len")

    def __contains__(self, word: str) -> bool:
        raise NotImplementedError("todo contains")

    def add(self, word: str, times: int = 1) -> None:
        """Adds searches of the word."""
        raise NotImplementedError("todo add")

    def frequency(self, word: str) -> int:
        """How often the word was added, 0 if it is absent."""
        raise NotImplementedError("todo frequency")

    def count_with_prefix(self, prefix: str) -> int:
        """The number of distinct words that start with the prefix."""
        raise NotImplementedError("todo count with prefix")

    def suggest(self, prefix: str, k: int) -> list[str]:
        """At most k words with the prefix, the most frequent first, then alphabetical."""
        raise NotImplementedError("todo suggest")

    def remove(self, word: str) -> bool:
        """Removes the word and the nodes that only it needed; False if it was absent."""
        raise NotImplementedError("todo remove")
