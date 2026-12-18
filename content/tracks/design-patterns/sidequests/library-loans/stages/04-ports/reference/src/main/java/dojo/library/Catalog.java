package dojo.library;

import java.util.Optional;

/** Port: what the library needs to know about a book it does not hold yet. */
public interface Catalog {

    record Entry(String isbn13, String title, String author, long priceCents) {}

    Optional<Entry> byIsbn(String isbn13);
}
