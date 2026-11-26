"""The overdue report, on its own: it only reads loans."""

from collections.abc import Iterable
from datetime import date

from records import Loan


def render(loans: Iterable[Loan], today: date) -> str:
    late = sorted(
        (loan for loan in loans if loan.days_late(today) > 0),
        key=lambda loan: (loan.member.member_id, loan.book.isbn),
    )
    if not late:
        return "Nothing overdue"
    lines = [f"{loan.member.member_id} {loan.book.title} ({loan.days_late(today)} days)" for loan in late]
    return f"Overdue on {today}:\n- " + "\n- ".join(lines)
