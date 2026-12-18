package dojo;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** The data behind the schema. Every method is one round trip to the database. */
public interface Store {
    /** The first {@code first} books by id. */
    List<Book> books(int first);

    /** The books with these ids; ids that do not exist are absent from the map. */
    Map<Long, Book> booksByIds(Set<Long> ids);

    /** The authors with these ids; ids that do not exist are absent from the map. */
    Map<Long, Author> authorsByIds(Set<Long> ids);

    /** Each author's books by id; authors without books are absent from the map. */
    Map<Long, List<Book>> booksByAuthorIds(Set<Long> authorIds);
}
