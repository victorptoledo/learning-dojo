package dojo;

import java.util.List;

/** The library the tests query. */
final class Library {
    private Library() {}

    static InMemoryStore store() {
        return new InMemoryStore(
                List.of(
                        new Book(10, "A Wizard of Earthsea", 1968, 1),
                        new Book(11, "The Left Hand of Darkness", 1969, 1),
                        new Book(12, "Solaris", 1961, 2),
                        new Book(13, "The Cyberiad", 1965, 2),
                        new Book(14, "A Lost Book", 1900, 9)),
                List.of(
                        new Author(1, "Ursula K. Le Guin", "US"),
                        new Author(2, "Stanisław Lem", "PL"),
                        new Author(3, "Anonymous", null)));
    }
}
