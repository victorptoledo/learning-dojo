"""Validates and executes queries against the schema in the README, batching every level."""

import itertools
from collections.abc import Iterable, Iterator, Sequence
from typing import Any

from query import Field, GraphQLError, Result
from store import Author, Book, Store

SCALARS = {"ID", "String", "Int"}
FIELDS = {
    "Query": {"books": "Book", "book": "Book", "author": "Author"},
    "Book": {"id": "ID", "title": "String", "year": "Int", "author": "Author"},
    "Author": {"id": "ID", "name": "String", "country": "String", "books": "Book"},
}
# The arguments of each field, and whether they are required.
ARGUMENTS = {
    "Query.books": {"first": False},
    "Query.book": {"id": True},
    "Query.author": {"id": True},
}


class Executor:
    def __init__(self, store: Store, max_depth: int) -> None:
        self._store = store
        self._max_depth = max_depth

    def execute(self, query: Sequence[Field]) -> Result:
        """The data and the field errors, or only errors when the query is not valid."""
        errors = list(_problems("Query", query, ()))
        depth = _depth(query)
        if depth > self._max_depth:
            message = f"Query depth {depth} exceeds the maximum of {self._max_depth}."
            errors.append(GraphQLError(message))
        if errors:
            return Result(None, errors)
        return Result({field.response_key: self._root(field, errors) for field in query}, errors)

    def _root(self, field: Field, errors: list[GraphQLError]) -> Any:
        if field.name == "books":
            first = int(field.args.get("first", 10))
            if not 1 <= first <= 50:
                message = 'Argument "first" must be between 1 and 50.'
                errors.append(GraphQLError(message, (field.response_key,)))
                return None
            return self._books(self._store.books(first), field.selection)
        text = str(field.args["id"])
        if not (text.isascii() and text.isdigit()):
            return None
        ids = {int(text)}
        if field.name == "book":
            outputs = self._books(list(self._store.books_by_ids(ids).values()), field.selection)
        else:
            authors = list(self._store.authors_by_ids(ids).values())
            outputs = self._authors(authors, field.selection)
        return outputs[0] if outputs else None

    def _books(self, books: list[Book], selection: Iterable[Field]) -> list[dict[str, Any]]:
        """One output per book."""
        outputs: list[dict[str, Any]] = [{} for _ in books]
        for field in selection:
            match field.name:
                case "id":
                    values = [str(book.id) for book in books]
                case "author":
                    values = self._authors_of(books, field.selection)
                case name:
                    values = [getattr(book, name) for book in books]
            _fill(outputs, field.response_key, values)
        return outputs

    def _authors(self, authors: list[Author], selection: Iterable[Field]) -> list[dict[str, Any]]:
        """One output per author."""
        outputs: list[dict[str, Any]] = [{} for _ in authors]
        for field in selection:
            match field.name:
                case "id":
                    values = [str(author.id) for author in authors]
                case "books":
                    values = self._books_of(authors, field.selection)
                case name:
                    values = [getattr(author, name) for author in authors]
            _fill(outputs, field.response_key, values)
        return outputs

    def _authors_of(self, books: list[Book], selection: Iterable[Field]) -> list[Any]:
        """The author of each book, or None."""
        ids = {book.author_id for book in books}
        found = self._store.authors_by_ids(ids) if ids else {}
        outputs = dict(zip(found, self._authors(list(found.values()), selection), strict=True))
        return [outputs.get(book.author_id) for book in books]

    def _books_of(self, authors: list[Author], selection: Iterable[Field]) -> list[Any]:
        """The list of books of each author."""
        ids = {author.id for author in authors}
        found = self._store.books_by_author_ids(ids) if ids else {}
        every_book = [book for books in found.values() for book in books]
        outputs = iter(self._books(every_book, selection))
        by_author = {id: list(itertools.islice(outputs, len(books))) for id, books in found.items()}
        return [by_author.get(author.id, []) for author in authors]


def _fill(outputs: list[dict[str, Any]], key: str, values: list[Any]) -> None:
    for output, value in zip(outputs, values, strict=True):
        output[key] = value


def _problems(
    type_name: str, selection: Iterable[Field], parent: tuple[str, ...]
) -> Iterator[GraphQLError]:
    for field in selection:
        path = (*parent, field.response_key)
        field_type = FIELDS[type_name].get(field.name)
        if field_type is None:
            message = f'Cannot query field "{field.name}" on type "{type_name}".'
            yield GraphQLError(message, path)
            continue
        arguments = ARGUMENTS.get(f"{type_name}.{field.name}", {})
        for name in field.args:
            if name not in arguments:
                message = f'Unknown argument "{name}" on field "{type_name}.{field.name}".'
                yield GraphQLError(message, path)
        for name, required in arguments.items():
            if required and name not in field.args:
                message = f'Field "{field.name}" argument "{name}" is required.'
                yield GraphQLError(message, path)
        if field_type in SCALARS:
            if field.selection:
                message = (
                    f'Field "{field.name}" must not have a selection '
                    f'since type "{field_type}" has no subfields.'
                )
                yield GraphQLError(message, path)
        elif field.selection:
            yield from _problems(field_type, field.selection, path)
        else:
            message = (
                f'Field "{field.name}" of type "{field_type}" must have a selection of subfields.'
            )
            yield GraphQLError(message, path)


def _depth(selection: Iterable[Field]) -> int:
    return max((1 + _depth(field.selection) for field in selection), default=0)
