"""Letters for the people of a house."""

from dataclasses import dataclass


class NotLoggedIn(Exception):
    """Nobody is logged in."""


class NotFound(Exception):
    """There is no such letter, or this user must not know about it."""


class Forbidden(Exception):
    """The user knows the letter but may not do this."""


@dataclass(frozen=True)
class User:
    name: str
    role: str


@dataclass
class Letter:
    id: int
    owner: str
    text: str
    opened: bool = False


class MailRoom:
    def __init__(self, letters: list[Letter]):
        self.letters = {letter.id: letter for letter in letters}

    def read(self, user: User | None, letter_id: int) -> str:
        # todo: everybody who is logged in can read everything
        if user is None:
            raise NotLoggedIn
        letter = self.letters[letter_id]
        letter.opened = True
        return letter.text

    def list(self, user: User | None) -> list[int]:
        raise NotImplementedError("todo list")

    def deliver(self, user: User | None, owner: str, text: str) -> int:
        raise NotImplementedError("todo deliver")

    def forward(self, user: User | None, letter_id: int, new_owner: str) -> None:
        raise NotImplementedError("todo forward")

    def throw_away(self, user: User | None, letter_id: int) -> None:
        raise NotImplementedError("todo throw_away")
