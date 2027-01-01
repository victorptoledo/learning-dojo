from datetime import date

from library.app import create
from library.domain.loan import Book


class Sent(list):
    """A notifier that remembers what it was told."""

    def send(self, member_id: str, message: str) -> None:
        self.append(f"{member_id}: {message}")


def test_a_loan_is_due_in_two_weeks_and_the_member_is_told():
    sent = Sent()
    library = create(lambda: date(2026, 3, 1), sent)
    library.books.add(Book("978-0", "Domain-Driven Design"))
    assert library.borrow_book.borrow("ada", "978-0").due_on == date(2026, 3, 15)
    assert sent == ["ada: Due back on 2026-03-15"]
