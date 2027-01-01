class FencedStore:
    """Storage that rejects writes from holders whose token has been superseded."""

    def __init__(self) -> None:
        raise NotImplementedError("todo fenced store")

    def write(self, key: str, value: str, token: int) -> None:
        raise NotImplementedError("todo write")

    def read(self, key: str) -> str | None:
        raise NotImplementedError("todo read")

    def highest_token(self) -> int:
        """The highest token seen (0 before any write)."""
        raise NotImplementedError("todo highest token")
