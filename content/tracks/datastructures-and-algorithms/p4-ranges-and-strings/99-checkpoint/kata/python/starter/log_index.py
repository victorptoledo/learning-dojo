class LogIndex:
    """An editable log that answers range questions about the patterns it watches."""

    def __init__(self) -> None:
        raise NotImplementedError("todo log index")

    def watch(self, pattern: str) -> None:
        """Starts counting a pattern, in the lines already there too."""
        raise NotImplementedError("todo watch")

    def append(self, line: str) -> int:
        """Adds a line at the end and returns its number, counting from 0."""
        raise NotImplementedError("todo append")

    def __len__(self) -> int:
        raise NotImplementedError("todo len")

    def __getitem__(self, number: int) -> str:
        """The text of a line."""
        raise NotImplementedError("todo get line")

    def __setitem__(self, number: int, line: str) -> None:
        """Replaces the text of a line."""
        raise NotImplementedError("todo set line")

    def count(self, pattern: str, start: int, stop: int) -> int:
        """The occurrences of a watched pattern in the lines [start, stop)."""
        raise NotImplementedError("todo count")

    def first_line_with(self, pattern: str, start: int) -> int:
        """The first line at or after start that contains the pattern, or -1."""
        raise NotImplementedError("todo first line with")

    def busiest_line(self, pattern: str, start: int, stop: int) -> int:
        """The line of [start, stop) with the most occurrences, the first one on ties."""
        raise NotImplementedError("todo busiest line")
