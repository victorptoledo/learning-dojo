"""The values the back office passes around, instead of lists and tuples."""

from dataclasses import dataclass
from datetime import date

from member_type import MemberType


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str


@dataclass(frozen=True)
class Member:
    member_id: str
    member_type: MemberType


@dataclass(frozen=True)
class Loan:
    member: Member
    book: Book
    due: date

    def days_late(self, today: date) -> int:
        return max(0, (today - self.due).days)
