"""Records, but the member type is still the string it was."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str


@dataclass(frozen=True)
class Member:
    member_id: str
    member_type: str


@dataclass(frozen=True)
class Loan:
    member: Member
    book: Book
    due: date

    def days_late(self, today: date) -> int:
        return max(0, (today - self.due).days)
