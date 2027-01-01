"""The composition root: the one place that knows the adapters."""

from dataclasses import dataclass

from library.adapters.in_memory_books import InMemoryBooks
from library.application.borrow_book import BorrowBook
from library.application.return_book import ReturnBook


@dataclass(frozen=True)
class Library:
    """The wired library. Do not change it."""

    borrow_book: BorrowBook
    return_book: ReturnBook
    books: InMemoryBooks


def create() -> Library:
    books = InMemoryBooks()
    return Library(BorrowBook(books), ReturnBook(), books)
