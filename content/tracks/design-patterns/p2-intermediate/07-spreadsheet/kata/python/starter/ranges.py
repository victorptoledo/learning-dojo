from collections.abc import Iterator


class Range:
    """A rectangle of cells such as A1:C2."""

    @classmethod
    def parse(cls, text: str) -> "Range":
        raise NotImplementedError

    def __iter__(self) -> Iterator[str]:
        """todo: walk the names row by row, computing each one as it goes."""
        raise NotImplementedError
