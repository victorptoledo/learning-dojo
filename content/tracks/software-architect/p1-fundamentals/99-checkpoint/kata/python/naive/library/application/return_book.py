from collections.abc import Callable
from datetime import date

from library.domain.ports import Loans, Notifier


class ReturnBook:
    """The use case: a book comes back, maybe late."""

    def __init__(
        self, loans: Loans, notifier: Notifier, today: Callable[[], date] = date.today
    ) -> None:
        self._loans = loans
        self._notifier = notifier
        self._today = today

    def give_back(self, isbn: str) -> int:
        loan = self._loans.by_isbn(isbn)
        if loan is None:
            raise ValueError(f"not on loan: {isbn}")
        self._loans.remove(isbn)
        fee = loan.late_fee_cents(self._today())
        if fee > 0:
            self._notifier.send(loan.member_id, f"Late fee: {fee} cents")
        return fee
