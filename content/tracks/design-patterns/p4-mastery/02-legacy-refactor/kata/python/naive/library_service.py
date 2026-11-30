"""Half done: records and helpers, but the member type is still a string compared in here."""

from datetime import date, timedelta

import overdue_report
from member_type import MemberType
from money import format_cents
from records import Book, Loan, Member

FINE_LIMIT_CENTS = 500


def _require_text(text: str | None, message: str) -> None:
    if not text or not text.strip():
        raise ValueError(message)



def _max_loans(member_type: str) -> int:
    return 3 if member_type == "student" else 10 if member_type == "staff" else 1


def _loan_days(member_type: str) -> int:
    return 14 if member_type == "student" else 28 if member_type == "staff" else 7


def _late_fee(member_type: str, days_late: int) -> int:
    if member_type == "student":
        return min(500, days_late * 10)
    return 0 if member_type == "staff" else days_late * 50

class LibraryService:
    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: dict[str, Loan] = {}
        self._fines: dict[str, int] = {}
        self._outbox: list[str] = []

    def add_book(self, isbn: str, title: str | None) -> None:
        _require_text(isbn, "isbn is required")
        _require_text(title, "title is required")
        if isbn in self._books:
            raise ValueError(f"book exists: {isbn}")
        self._books[isbn] = Book(isbn, title or "")

    def add_member(self, member_id: str, member_type: str) -> None:
        _require_text(member_id, "member id is required")
        MemberType.parse(member_type)
        if member_id in self._members:
            raise ValueError(f"member exists: {member_id}")
        self._members[member_id] = Member(member_id, member_type)
        self._fines[member_id] = 0

    def borrow(self, member_id: str, isbn: str, today: date) -> date:
        member = self._member(member_id)
        book = self._book(isbn)
        if isbn in self._loans:
            raise RuntimeError(f"already on loan: {isbn}")
        if self._fines[member_id] > FINE_LIMIT_CENTS:
            raise RuntimeError(f"unpaid fines: {member_id}")
        if self._loans_of(member) >= _max_loans(member.member_type):
            raise RuntimeError(f"loan limit reached: {member_id}")
        loan = Loan(member, book, today + timedelta(days=_loan_days(member.member_type)))
        self._loans[isbn] = loan
        self._outbox.append(f'{member_id}: you borrowed "{book.title}", due {loan.due}')
        return loan.due

    def give_back(self, member_id: str, isbn: str, today: date) -> int:
        loan = self._loans.get(isbn)
        if loan is None or loan.member.member_id != member_id:
            raise RuntimeError(f"{member_id} has not borrowed {isbn}")
        days_late = loan.days_late(today)
        fee = _late_fee(loan.member.member_type, days_late)
        del self._loans[isbn]
        self._fines[member_id] += fee
        if fee > 0:
            self._outbox.append(f'{member_id}: "{loan.book.title}" was {days_late} days late, fee {format_cents(fee)}')
        return fee

    def pay_fine(self, member_id: str, cents: int) -> None:
        self._member(member_id)
        if cents <= 0:
            raise ValueError("payment must be positive")
        owed = self._fines[member_id]
        if cents > owed:
            raise ValueError(f"payment exceeds fines: {owed}")
        self._fines[member_id] = owed - cents

    def fines(self, member_id: str) -> int:
        self._member(member_id)
        return self._fines[member_id]

    def overdue_report(self, today: date) -> str:
        return overdue_report.render(self._loans.values(), today)

    def outbox(self) -> list[str]:
        return list(self._outbox)

    def _member(self, member_id: str) -> Member:
        member = self._members.get(member_id)
        if member is None:
            raise ValueError(f"unknown member: {member_id}")
        return member

    def _book(self, isbn: str) -> Book:
        book = self._books.get(isbn)
        if book is None:
            raise ValueError(f"unknown book: {isbn}")
        return book

    def _loans_of(self, member: Member) -> int:
        return sum(1 for loan in self._loans.values() if loan.member == member)
