from datetime import date, timedelta

from library.adapters.in_memory_loans import INSTANCE
from library.domain.loan import LoanRefusedError

MAX_LOANS = 3
LOAN_DAYS = timedelta(days=14)


class LoanPolicy:
    """Who may borrow, and for how long."""

    def check_can_borrow(self, member_id: str) -> None:
        current = INSTANCE.by_member(member_id)
        today = date.today()
        if any(loan.is_overdue(today) for loan in current):
            raise LoanRefusedError("member has an overdue loan")
        if len(current) >= MAX_LOANS:
            raise LoanRefusedError(f"member has {MAX_LOANS} loans")

    def due_date(self) -> date:
        return date.today() + LOAN_DAYS
