package dojo.library;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

/** One unit of reading: each row becomes one object, at most once. See README.md. */
public final class Session {

    public Session(Database db) {
        throw new UnsupportedOperationException("todo: keep the database");
    }

    public Optional<Book> book(String isbn) {
        throw new UnsupportedOperationException("todo: write book");
    }

    public List<Book> books(Collection<String> isbns) {
        throw new UnsupportedOperationException("todo: write books");
    }

    public Optional<Member> member(String id) {
        throw new UnsupportedOperationException("todo: write member");
    }

    public List<Member> members(Collection<String> ids) {
        throw new UnsupportedOperationException("todo: write members");
    }
}
