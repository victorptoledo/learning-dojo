from typing import NamedTuple


class Token(NamedTuple):
    """What a session has seen of one partition: the epoch it saw it in and the position."""

    epoch: int
    position: int


class Session:
    """A client's session: one token per partition it has written to or read from."""

    def __init__(self) -> None:
        self._tokens: dict[int, Token] = {}

    def token(self, partition: int) -> Token | None:
        """The token of a partition, or None if the session has not touched it yet."""
        return self._tokens.get(partition)

    def advance(self, partition: int, token: Token) -> None:
        """Replaces the token of a partition. The store decides what the new token is."""
        self._tokens[partition] = token
