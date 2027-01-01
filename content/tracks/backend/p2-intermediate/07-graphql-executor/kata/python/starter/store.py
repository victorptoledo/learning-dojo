"""The data behind the schema. Written for you."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Author:
    id: int
    name: str
    country: str | None


@dataclass(frozen=True, slots=True)
class Book:
    id: int
    title: str
    year: int
    author_id: int


class Store(Protocol):
    """Every method is one round trip to the database. Ids that do not exist, and authors without
    books, are not in the answer."""

    def books(self, first: int) -> list[Book]: ...

    def books_by_ids(self, ids: set[int]) -> dict[int, Book]: ...

    def authors_by_ids(self, ids: set[int]) -> dict[int, Author]: ...

    def books_by_author_ids(self, ids: set[int]) -> dict[int, list[Book]]: ...


class InMemoryStore:
    """Records every call in `calls`, such as "authors_by_ids [1, 2]"."""

    def __init__(self, books: Iterable[Book], authors: Iterable[Author]) -> None:
        self._books = sorted(books, key=lambda book: book.id)
        self._authors = list(authors)
        self.calls: list[str] = []

    def books(self, first: int) -> list[Book]:
        self.calls.append(f"books {first}")
        return self._books[:first]

    def books_by_ids(self, ids: set[int]) -> dict[int, Book]:
        self.calls.append(f"books_by_ids {sorted(ids)}")
        return {book.id: book for book in self._books if book.id in ids}

    def authors_by_ids(self, ids: set[int]) -> dict[int, Author]:
        self.calls.append(f"authors_by_ids {sorted(ids)}")
        return {author.id: author for author in self._authors if author.id in ids}

    def books_by_author_ids(self, ids: set[int]) -> dict[int, list[Book]]:
        self.calls.append(f"books_by_author_ids {sorted(ids)}")
        found: dict[int, list[Book]] = {}
        for book in self._books:
            if book.author_id in ids:
                found.setdefault(book.author_id, []).append(book)
        return found
