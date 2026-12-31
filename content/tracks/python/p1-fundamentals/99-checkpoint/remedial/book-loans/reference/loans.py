"""Reports about the books a library has lent."""

from collections import defaultdict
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
    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 3:
        raise ValueError(f"expected 3 fields: {line!r}")
    member, title, days_text = parts
    if not member or not title:
        raise ValueError(f"blank member or title: {line!r}")
    days = int(days_text)  # raises ValueError by itself
    if days < 0:
        raise ValueError(f"negative days: {line!r}")
    return Loan(member, title, days)


def read_loans(lines: Iterable[str]) -> tuple[list[Loan], list[int]]:
    """The loans that parse, and the numbers of the lines that do not."""
    loans: list[Loan] = []
    bad: list[int] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            loans.append(parse_loan(line))
        except ValueError:
            bad.append(number)
    return loans, bad


def titles_by_member(loans: Iterable[Loan]) -> dict[str, list[str]]:
    """Member -> their titles, sorted; members in alphabetical order."""
    titles: defaultdict[str, list[str]] = defaultdict(list)
    for loan in loans:
        titles[loan.member].append(loan.title)
    return {member: sorted(titles[member]) for member in sorted(titles)}


def late(loans: Iterable[Loan], *, limit: int = 14) -> list[tuple[str, int]]:
    """(title, days over the limit) of the late loans, the latest first."""
    over = [(loan.title, loan.days - limit) for loan in loans if loan.days > limit]
    return sorted(over, key=lambda item: (-item[1], item[0]))
