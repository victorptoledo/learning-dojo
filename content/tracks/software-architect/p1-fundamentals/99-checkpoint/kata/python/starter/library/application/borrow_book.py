from datetime import date

from library.adapters.console_notifier import ConsoleNotifier
from library.adapters.in_memory_books import InMemoryBooks
from library.adapters.in_memory_loans import INSTANCE
from library.domain.loan import Loan, LoanRefusedError
from library.domain.loan_policy import LoanPolicy


class BorrowBook:
    """The use case: a member borrows a book."""

    def __init__(self, books: InMemoryBooks) -> None:
        self._books = books
        self._policy = LoanPolicy()

    def borrow(self, member_id: str, isbn: str) -> Loan:
        if self._books.find(isbn) is None:
            raise ValueError(f"unknown book {isbn}")
        if INSTANCE.by_isbn(isbn) is not None:
            raise LoanRefusedError(f"already on loan: {isbn}")
        self._policy.check_can_borrow(member_id)
        loan = Loan(isbn, member_id, date.today(), self._policy.due_date())
        INSTANCE.add(loan)
        print(f"loan of {isbn} to {member_id}")
        ConsoleNotifier.send(member_id, f"Due back on {loan.due_on}")
        return loan
