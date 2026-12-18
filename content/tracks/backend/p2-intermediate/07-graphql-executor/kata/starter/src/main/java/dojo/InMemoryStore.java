package dojo;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** A store in memory that records every call, so tests can count round trips. */
public final class InMemoryStore implements Store {
    private final List<Book> books;
    private final List<Author> authors;
    private final List<String> calls = new ArrayList<>();

    public InMemoryStore(List<Book> books, List<Author> authors) {
        this.books = books.stream().sorted(Comparator.comparingLong(Book::id)).toList();
        this.authors = List.copyOf(authors);
    }

    /** The calls so far, such as {@code "authorsByIds [1, 2]"}, ids in ascending order. */
    public List<String> calls() {
        return List.copyOf(calls);
    }

    @Override
    public List<Book> books(int first) {
        calls.add("books " + first);
        return books.stream().limit(first).toList();
    }

    @Override
    public Map<Long, Book> booksByIds(Set<Long> ids) {
        calls.add("booksByIds " + new TreeSet<>(ids));
        var found = new LinkedHashMap<Long, Book>();
        books.stream().filter(b -> ids.contains(b.id())).forEach(b -> found.put(b.id(), b));
        return found;
    }

    @Override
    public Map<Long, Author> authorsByIds(Set<Long> ids) {
        calls.add("authorsByIds " + new TreeSet<>(ids));
        var found = new LinkedHashMap<Long, Author>();
        authors.stream().filter(a -> ids.contains(a.id())).forEach(a -> found.put(a.id(), a));
        return found;
    }

    @Override
    public Map<Long, List<Book>> booksByAuthorIds(Set<Long> authorIds) {
        calls.add("booksByAuthorIds " + new TreeSet<>(authorIds));
        var found = new LinkedHashMap<Long, List<Book>>();
        for (var book : books) {
            if (authorIds.contains(book.authorId())) {
                found.computeIfAbsent(book.authorId(), id -> new ArrayList<>()).add(book);
            }
        }
        return found;
    }
}
