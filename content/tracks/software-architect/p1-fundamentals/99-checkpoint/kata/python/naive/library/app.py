"""The composition root: the one place that knows the adapters."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

from library.adapters.in_memory_books import InMemoryBooks
from library.adapters.in_memory_loans import InMemoryLoans
from library.application.borrow_book import BorrowBook
from library.application.return_book import ReturnBook
from library.domain.ports import Notifier


@dataclass(frozen=True)
class Library:
    """The wired library. Do not change it."""

    borrow_book: BorrowBook
    return_book: ReturnBook
    books: InMemoryBooks


def create(today: Callable[[], date], notifier: Notifier) -> Library:
    books, loans = InMemoryBooks(), InMemoryLoans()
    return Library(
        BorrowBook(books, loans, notifier, today), ReturnBook(loans, notifier, today), books
    )
