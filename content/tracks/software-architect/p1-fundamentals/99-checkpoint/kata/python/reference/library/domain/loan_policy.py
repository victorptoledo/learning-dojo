from collections.abc import Sequence
from datetime import date, timedelta

from library.domain.loan import Loan, LoanRefusedError

MAX_LOANS = 3
LOAN_DAYS = timedelta(days=14)


class LoanPolicy:
    """Who may borrow, and for how long. Pure: everything it needs comes in as arguments."""

    def check_can_borrow(self, current: Sequence[Loan], today: date) -> None:
        if any(loan.is_overdue(today) for loan in current):
            raise LoanRefusedError("member has an overdue loan")
        if len(current) >= MAX_LOANS:
            raise LoanRefusedError(f"member has {MAX_LOANS} loans")

    def due_date(self, borrowed_on: date) -> date:
        return borrowed_on + LOAN_DAYS
