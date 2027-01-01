from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Book:
    isbn: str
    title: str


@dataclass(frozen=True)
class Loan:
    """A book lent to a member. Do not change it."""

    isbn: str
    member_id: str
    borrowed_on: date
    due_on: date

    def is_overdue(self, today: date) -> bool:
        return today > self.due_on

    def late_fee_cents(self, returned_on: date) -> int:
        """25 cents per day after the due date, at most 1000."""
        days_late = max(0, (returned_on - self.due_on).days)
        return min(1000, days_late * 25)


class LoanRefusedError(Exception):
    """A loan the library's rules do not allow."""
