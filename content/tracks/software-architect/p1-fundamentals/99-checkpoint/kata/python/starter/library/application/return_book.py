from datetime import date

from library.adapters.console_notifier import ConsoleNotifier
from library.adapters.in_memory_loans import INSTANCE


class ReturnBook:
    """The use case: a book comes back, maybe late."""

    def give_back(self, isbn: str) -> int:
        loan = INSTANCE.by_isbn(isbn)
        if loan is None:
            raise ValueError(f"not on loan: {isbn}")
        INSTANCE.remove(isbn)
        fee = loan.late_fee_cents(date.today())
        if fee > 0:
            ConsoleNotifier.send(loan.member_id, f"Late fee: {fee} cents")
        return fee
