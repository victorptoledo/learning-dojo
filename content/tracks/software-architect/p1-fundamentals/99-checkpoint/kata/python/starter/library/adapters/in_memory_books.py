from library.domain.loan import Book


class InMemoryBooks:
    """Driven adapter: the catalogue, in memory."""

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}

    def add(self, book: Book) -> None:
        self._books[book.isbn] = book

    def find(self, isbn: str) -> Book | None:
        return self._books.get(isbn)
