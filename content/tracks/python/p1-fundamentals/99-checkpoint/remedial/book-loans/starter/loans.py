"""Reports about the books a library has lent."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Loan:
    """A book that a member has had for some days."""

    member: str
    title: str
    days: int


def parse_loan(line: str) -> Loan:
    """The loan written as `member; title; days`; ValueError when it is malformed."""
    raise NotImplementedError("todo: write parse_loan()")


def read_loans(lines: Iterable[str]) -> tuple[list[Loan], list[int]]:
    """The loans that parse, and the numbers of the lines that do not."""
    raise NotImplementedError("todo: write read_loans()")


def titles_by_member(loans: Iterable[Loan]) -> dict[str, list[str]]:
    """Member -> their titles, sorted; members in alphabetical order."""
    raise NotImplementedError("todo: write titles_by_member()")


def late(loans: Iterable[Loan], *, limit: int = 14) -> list[tuple[str, int]]:
    """(title, days over the limit) of the late loans, the latest first."""
    raise NotImplementedError("todo: write late()")
