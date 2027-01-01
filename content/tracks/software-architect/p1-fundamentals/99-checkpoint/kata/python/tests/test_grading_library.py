import inspect
from datetime import date, timedelta

import library.adapters.in_memory_loans as loans_module
import pytest
from grading_graph import scan
from library.adapters.in_memory_loans import InMemoryLoans
from library.app import create
from library.domain.loan import Book, Loan, LoanRefusedError
from library.domain.loan_policy import LoanPolicy
from library.domain.ports import Books, Loans, Notifier

GRAPH = scan("library")


class World:
    """A library with five books, a clock the test moves and a notifier it reads."""

    def __init__(self) -> None:
        self.day = date(2026, 3, 1)
        self.sent: list[str] = []
        self.library = create(lambda: self.day, self)
        for isbn in ("b1", "b2", "b3", "b4", "b5"):
            self.library.books.add(Book(isbn, f"Book {isbn}"))
        self.borrow = self.library.borrow_book.borrow
        self.give_back = self.library.return_book.give_back

    def send(self, member_id: str, message: str) -> None:
        self.sent.append(f"{member_id}: {message}")

    def advance(self, days: int) -> None:
        self.day += timedelta(days=days)


@pytest.fixture
def world() -> World:
    return World()


def uses(package: str, *forbidden: str) -> list[str]:
    return [
        f"{module} -> {used}"
        for module, targets in GRAPH.items()
        if module.startswith(package)
        for used in targets
        if used.startswith(forbidden)
    ]


def test_structure_the_domain_uses_only_itself():
    assert "library.domain.loan_policy" in GRAPH, "the scan found no library modules"
    outer = ("library.application", "library.adapters", "library.app", "ambient")
    assert uses("library.domain", *outer) == []


def test_structure_the_application_uses_no_adapter():
    assert uses("library.application", "library.adapters", "library.app.", "ambient") == []


def test_the_ports_are_protocols_in_the_domain():
    for port in (Books, Loans, Notifier):
        is_protocol = getattr(port, "_is_protocol", False)
        assert is_protocol or inspect.isabstract(port), f"{port.__name__} should be a Protocol"


def test_in_memory_loans_is_no_longer_a_global():
    everywhere = [*vars(loans_module).values(), *vars(InMemoryLoans).values()]
    assert not any(isinstance(value, InMemoryLoans) for value in everywhere)


def test_two_libraries_do_not_share_loans(world):
    other = World()
    world.borrow("ada", "b1")
    other.borrow("bob", "b1")


def test_a_loan_runs_fourteen_days_from_the_clock(world):
    assert world.borrow("ada", "b1") == Loan("b1", "ada", date(2026, 3, 1), date(2026, 3, 15))
    assert world.sent == ["ada: Due back on 2026-03-15"]


def test_unknown_and_lent_books_are_refused(world):
    with pytest.raises(ValueError, match="^unknown book nope$"):
        world.borrow("ada", "nope")
    world.borrow("ada", "b1")
    with pytest.raises(LoanRefusedError, match="^already on loan: b1$"):
        world.borrow("bob", "b1")


def test_a_fourth_loan_is_refused(world):
    for isbn in ("b1", "b2", "b3"):
        world.borrow("ada", isbn)
    with pytest.raises(LoanRefusedError, match="^member has 3 loans$"):
        world.borrow("ada", "b4")
    world.borrow("bob", "b4")


def test_an_overdue_loan_blocks_new_loans_before_the_count_does(world):
    world.borrow("ada", "b1")
    world.advance(14)
    world.borrow("ada", "b2")
    world.borrow("ada", "b3")
    world.advance(1)
    with pytest.raises(LoanRefusedError, match="^member has an overdue loan$"):
        world.borrow("ada", "b4")


def test_an_on_time_return_costs_nothing_and_sends_nothing(world):
    world.borrow("ada", "b1")
    world.sent.clear()
    world.advance(14)
    assert world.give_back("b1") == 0
    assert world.sent == []
    world.borrow("bob", "b1")


def test_a_late_return_is_charged_and_told(world):
    world.borrow("ada", "b1")
    world.sent.clear()
    world.advance(17)
    assert world.give_back("b1") == 75
    assert world.sent == ["ada: Late fee: 75 cents"]


def test_the_late_fee_is_capped(world):
    world.borrow("ada", "b1")
    world.advance(200)
    assert world.give_back("b1") == 1000


def test_returning_a_book_that_is_not_lent_fails(world):
    with pytest.raises(ValueError, match="^not on loan: b1$"):
        world.give_back("b1")


def test_the_policy_is_pure():
    policy, today = LoanPolicy(), date(2026, 1, 10)
    assert policy.due_date(today) == date(2026, 1, 24)
    policy.check_can_borrow([], today)
    late = Loan("x", "ada", date(2025, 12, 1), date(2025, 12, 15))
    with pytest.raises(LoanRefusedError):
        policy.check_can_borrow([late], today)
