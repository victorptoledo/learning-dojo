"""Characterisation tests: they pin today's behaviour, so they pass before and after the
refactoring. Keep them green after every small step."""

from datetime import date, timedelta

import pytest
from library_service import LibraryService

DAY = date(2026, 1, 5)


def library() -> LibraryService:
    library = LibraryService()
    library.add_book("111", "Dune")
    library.add_book("222", "Emma")
    library.add_member("sam", "student")
    library.add_member("pat", "staff")
    library.add_member("gus", "guest")
    return library


def test_loan_periods_depend_on_the_member_type():
    lib = library()
    assert lib.borrow("sam", "111", DAY) == DAY + timedelta(days=14)
    assert lib.borrow("gus", "222", DAY) == DAY + timedelta(days=7)
    assert lib.outbox() == ['sam: you borrowed "Dune", due 2026-01-19', 'gus: you borrowed "Emma", due 2026-01-12']


def test_late_returns_cost_by_member_type():
    lib = library()
    lib.borrow("sam", "111", DAY)
    assert lib.give_back("sam", "111", DAY + timedelta(days=17)) == 30
    lib.borrow("gus", "111", DAY)
    assert lib.give_back("gus", "111", DAY + timedelta(days=10)) == 150
    assert lib.fines("sam") == 30
    assert lib.outbox()[-1] == 'gus: "Dune" was 3 days late, fee 1.50'


def test_the_overdue_report_lists_late_loans():
    lib = library()
    lib.borrow("gus", "111", DAY)
    lib.borrow("pat", "222", DAY)
    assert lib.overdue_report(DAY + timedelta(days=15)) == "Overdue on 2026-01-20:\n- gus Dune (8 days)"
    assert lib.overdue_report(DAY) == "Nothing overdue"
    with pytest.raises(RuntimeError):
        lib.borrow("sam", "111", DAY)
