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

    @staticmethod
    def _is_clerk(user: User | None) -> bool:
        if user is None:
            raise NotLoggedIn("please log in")
        return user.role == "clerk"

    @staticmethod
    def _owns(user: User, letter: Letter) -> bool:
        return user.role in ("resident", "clerk") and letter.owner == user.name

    def _find(self, user: User | None, letter_id: int) -> tuple[Letter, bool]:
        """The letter and whether the user owns it. Hides letters of other people."""
        clerk = self._is_clerk(user)
        letter = self.letters.get(letter_id)
        if letter is None or not (clerk or self._owns(user, letter)):
            raise NotFound("no such letter")
        return letter, self._owns(user, letter)

    def read(self, user: User | None, letter_id: int) -> str:
        letter, owner = self._find(user, letter_id)
        if not owner:
            raise Forbidden("only the owner reads a letter")
        letter.opened = True
        return letter.text

    def list(self, user: User | None) -> list[int]:
        clerk = self._is_clerk(user)
        return sorted(l.id for l in self.letters.values() if clerk or self._owns(user, l))

    def deliver(self, user: User | None, owner: str, text: str) -> int:
        if not self._is_clerk(user):
            raise Forbidden("only a clerk delivers letters")
        new_id = max(self.letters, default=0) + 1
        self.letters[new_id] = Letter(new_id, owner, text)
        return new_id

    def forward(self, user: User | None, letter_id: int, new_owner: str) -> None:
        letter, _ = self._find(user, letter_id)
        if letter.opened:
            raise Forbidden("the letter is open")
        letter.owner = new_owner

    def throw_away(self, user: User | None, letter_id: int) -> None:
        letter, owner = self._find(user, letter_id)
        if not owner:
            raise Forbidden("only the owner throws a letter away")
        del self.letters[letter.id]
