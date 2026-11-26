"""Replaces the member-type strings: every rule that varies by type lives here."""

from enum import Enum


class MemberType(Enum):
    # (max loans, loan days, cents a day, fee cap or None)
    STUDENT = (3, 14, 10, 500)
    STAFF = (10, 28, 0, None)
    GUEST = (1, 7, 50, None)

    def __init__(self, max_loans: int, loan_days: int, cents_a_day: int, cap: int | None) -> None:
        self.max_loans = max_loans
        self.loan_days = loan_days
        self._cents_a_day = cents_a_day
        self._cap = cap

    @classmethod
    def parse(cls, text: str) -> "MemberType":
        for member_type in cls:
            if member_type.name.lower() == text:
                return member_type
        raise ValueError(f"unknown member type: {text}")

    def late_fee_cents(self, days_late: int) -> int:
        fee = days_late * self._cents_a_day
        return fee if self._cap is None else min(self._cap, fee)
