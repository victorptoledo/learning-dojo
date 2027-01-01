from collections.abc import Callable
from datetime import date

from library.domain.loan import Loan, LoanRefusedError
from library.domain.loan_policy import LoanPolicy
from library.domain.ports import Books, Loans, Notifier


class BorrowBook:
    """The use case: a member borrows a book."""

    def __init__(
        self, books: Books, loans: Loans, notifier: Notifier, today: Callable[[], date]
    ) -> None:
        self._books = books
        self._loans = loans
        self._notifier = notifier
        self._today = today
        self._policy = LoanPolicy()

    def borrow(self, member_id: str, isbn: str) -> Loan:
        if self._books.find(isbn) is None:
            raise ValueError(f"unknown book {isbn}")
        if self._loans.by_isbn(isbn) is not None:
            raise LoanRefusedError(f"already on loan: {isbn}")
        today = self._today()
        self._policy.check_can_borrow(self._loans.by_member(member_id), today)
        loan = Loan(isbn, member_id, today, self._policy.due_date(today))
        self._loans.add(loan)
        self._notifier.send(member_id, f"Due back on {loan.due_on}")
        return loan
