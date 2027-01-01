"""The driven ports: what the library needs from the outside, in its own words."""

from typing import Protocol

from library.domain.loan import Book, Loan


class Books(Protocol):
    """The catalogue."""

    def find(self, isbn: str) -> Book | None: ...


class Loans(Protocol):
    """The open loans."""

    def by_member(self, member_id: str) -> list[Loan]: ...

    def by_isbn(self, isbn: str) -> Loan | None: ...

    def add(self, loan: Loan) -> None: ...

    def remove(self, isbn: str) -> None: ...


class Notifier(Protocol):
    """Telling a member something."""

    def send(self, member_id: str, message: str) -> None: ...
