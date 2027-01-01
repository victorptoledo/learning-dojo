"""The library the tests query."""

from store import Author, Book, InMemoryStore


def library() -> InMemoryStore:
    books = [
        Book(10, "A Wizard of Earthsea", 1968, 1),
        Book(11, "The Left Hand of Darkness", 1969, 1),
        Book(12, "Solaris", 1961, 2),
        Book(13, "The Cyberiad", 1965, 2),
        Book(14, "A Lost Book", 1900, 9),
    ]
    authors = [
        Author(1, "Ursula K. Le Guin", "US"),
        Author(2, "Stanisław Lem", "PL"),
        Author(3, "Anonymous", None),
    ]
    return InMemoryStore(books, authors)
