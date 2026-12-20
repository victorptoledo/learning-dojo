package dojo.library;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;

/** One unit of reading: each row becomes one object, at most once. See README.md. */
public final class Session {

    private final Database db;
    private final Map<String, Book> books = new HashMap<>();
    private final Map<String, Member> members = new HashMap<>();

    public Session(Database db) {
        this.db = db;
    }

    public Optional<Book> book(String isbn) {
        return books(List.of(isbn)).stream().findFirst();
    }

    public List<Book> books(Collection<String> isbns) {
        return load(isbns, books, "books", "isbn", Mappers::book);
    }

    public Optional<Member> member(String id) {
        return members(List.of(id)).stream().findFirst();
    }

    public List<Member> members(Collection<String> ids) {
        return load(ids, members, "members", "id", row -> Mappers.member(row, () -> {
            throw new UnsupportedOperationException("loans are loaded in stage 2");
        }));
    }

    private <T> List<T> load(Collection<String> keys, Map<String, T> identity, String table, String column,
            Function<Map<String, String>, T> mapper) {
        List<String> wanted = new ArrayList<>(new LinkedHashSet<>(keys));
        List<String> missing = wanted.stream().filter(k -> !identity.containsKey(k)).toList();
        if (!missing.isEmpty()) {
            for (Map<String, String> row : db.select(table, column, missing)) {
                identity.putIfAbsent(row.get(column), mapper.apply(row));
            }
        }
        return wanted.stream().filter(identity::containsKey).map(identity::get).toList();
    }
}
