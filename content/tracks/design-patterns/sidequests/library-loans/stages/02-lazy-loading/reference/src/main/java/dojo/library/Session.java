package dojo.library;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;

/** One unit of reading: each row becomes one object, at most once, and loans load when needed. See README.md. */
public final class Session {

    private final Database db;
    private final Map<String, Book> books = new HashMap<>();
    private final Map<String, Member> members = new HashMap<>();
    private final Map<String, Lazy<List<Loan>>> loans = new HashMap<>();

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
        return load(ids, members, "members", "id", row -> {
            String id = row.get("id");
            Lazy<List<Loan>> lazy = new Lazy<>(() -> fetchLoans(List.of(id)).getOrDefault(id, List.of()));
            loans.put(id, lazy);
            return Mappers.member(row, lazy);
        });
    }

    /** Loads the loans of every given member not loaded yet, in one query. */
    public void preloadLoans(Collection<Member> wanted) {
        List<String> ids = wanted.stream()
                .map(Member::id)
                .distinct()
                .filter(id -> loans.containsKey(id) && !loans.get(id).isLoaded())
                .toList();
        if (ids.isEmpty()) {
            return;
        }
        Map<String, List<Loan>> found = fetchLoans(ids);
        for (String id : ids) {
            loans.get(id).set(found.getOrDefault(id, List.of()));
        }
    }

    private Map<String, List<Loan>> fetchLoans(List<String> memberIds) {
        Map<String, List<Loan>> byMember = new LinkedHashMap<>();
        for (Map<String, String> row : db.select("loans", "member", memberIds)) {
            Loan loan = Mappers.loan(row);
            byMember.computeIfAbsent(loan.member(), m -> new ArrayList<>()).add(loan);
        }
        byMember.replaceAll((m, list) -> List.copyOf(list));
        return byMember;
    }

    private <T> List<T> load(Collection<String> keys, Map<String, T> identity, String table, String column,
            Function<Map<String, String>, T> mapper) {
        List<String> wanted = new ArrayList<>(new LinkedHashSet<>(keys));
        List<String> missing = wanted.stream().filter(k -> !identity.containsKey(k)).toList();
        if (!missing.isEmpty()) {
            for (Map<String, String> row : db.select(table, column, missing)) {
                identity.computeIfAbsent(row.get(column), k -> mapper.apply(row));
            }
        }
        return wanted.stream().filter(identity::containsKey).map(identity::get).toList();
    }
}
