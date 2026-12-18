package dojo;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Validates and executes queries against the schema in the README, batching every level. */
public final class Executor {
    private static final Set<String> SCALARS = Set.of("ID", "String", "Int");
    private static final Map<String, Map<String, String>> FIELDS = Map.of(
            "Query", Map.of("books", "Book", "book", "Book", "author", "Author"),
            "Book", Map.of("id", "ID", "title", "String", "year", "Int", "author", "Author"),
            "Author", Map.of("id", "ID", "name", "String", "country", "String", "books", "Book"));
    private static final Map<String, Set<String>> ARGUMENTS = Map.of(
            "Query.books", Set.of("first"), "Query.book", Set.of("id"), "Query.author", Set.of("id"));
    private static final Set<String> REQUIRED = Set.of("Query.book.id", "Query.author.id");

    private final Store store;
    private final int maxDepth;

    public Executor(Store store, int maxDepth) {
        this.store = store;
        this.maxDepth = maxDepth;
    }

    public Result execute(List<Field> query) {
        var errors = new ArrayList<GraphQLError>();
        validate("Query", query, List.of(), errors);
        int depth = depth(query);
        if (depth > maxDepth) {
            errors.add(new GraphQLError(
                    "Query depth " + depth + " exceeds the maximum of " + maxDepth + ".", List.of()));
        }
        if (!errors.isEmpty()) {
            return new Result(null, errors);
        }
        var data = new LinkedHashMap<String, Object>();
        for (var field : query) {
            executeRoot(field, data, errors);
        }
        return new Result(data, errors);
    }

    // ---- validation ----------------------------------------------------------------------

    private static void validate(String type, List<Field> selection, List<String> parent, List<GraphQLError> errors) {
        for (var field : selection) {
            var path = append(parent, field.responseKey());
            var fieldType = FIELDS.get(type).get(field.name());
            if (fieldType == null) {
                errors.add(new GraphQLError(
                        "Cannot query field \"" + field.name() + "\" on type \"" + type + "\".", path));
                continue;
            }
            var allowed = ARGUMENTS.getOrDefault(type + "." + field.name(), Set.of());
            for (var argument : field.args().keySet()) {
                if (!allowed.contains(argument)) {
                    errors.add(new GraphQLError("Unknown argument \"" + argument + "\" on field \""
                            + type + "." + field.name() + "\".", path));
                }
            }
            for (var argument : allowed) {
                if (REQUIRED.contains(type + "." + field.name() + "." + argument) && !field.args().containsKey(argument)) {
                    errors.add(new GraphQLError("Field \"" + field.name() + "\" argument \"" + argument
                            + "\" is required.", path));
                }
            }
            boolean scalar = SCALARS.contains(fieldType);
            if (scalar && !field.selection().isEmpty()) {
                errors.add(new GraphQLError("Field \"" + field.name() + "\" must not have a selection since type \""
                        + fieldType + "\" has no subfields.", path));
            } else if (!scalar && field.selection().isEmpty()) {
                errors.add(new GraphQLError("Field \"" + field.name() + "\" of type \"" + fieldType
                        + "\" must have a selection of subfields.", path));
            } else if (!scalar) {
                validate(fieldType, field.selection(), path, errors);
            }
        }
    }

    private static int depth(List<Field> selection) {
        int deepest = 0;
        for (var field : selection) {
            deepest = Math.max(deepest, 1 + depth(field.selection()));
        }
        return deepest;
    }

    private static List<String> append(List<String> path, String key) {
        var longer = new ArrayList<>(path);
        longer.add(key);
        return longer;
    }

    // ---- execution -----------------------------------------------------------------------

    private void executeRoot(Field field, Map<String, Object> data, List<GraphQLError> errors) {
        var key = field.responseKey();
        switch (field.name()) {
            case "books" -> {
                int first = ((Number) field.args().getOrDefault("first", 10)).intValue();
                if (first < 1 || first > 50) {
                    errors.add(new GraphQLError("Argument \"first\" must be between 1 and 50.", List.of(key)));
                    data.put(key, null);
                    return;
                }
                var books = store.books(first);
                var outputs = objects(books.size());
                resolveBooks(books, outputs, field.selection());
                data.put(key, outputs);
            }
            case "book" -> {
                var id = parseId(field.args().get("id"));
                var book = id == null ? null : store.booksByIds(Set.of(id)).get(id);
                data.put(key, book == null ? null : one(book, field.selection(), this::resolveBooks));
            }
            case "author" -> {
                var id = parseId(field.args().get("id"));
                var author = id == null ? null : store.authorsByIds(Set.of(id)).get(id);
                data.put(key, author == null ? null : one(author, field.selection(), this::resolveAuthors));
            }
            default -> throw new IllegalStateException("validated: " + field.name());
        }
    }

    private interface Resolver<T> {
        void resolve(List<T> parents, List<Map<String, Object>> outputs, List<Field> selection);
    }

    private static <T> Map<String, Object> one(T parent, List<Field> selection, Resolver<T> resolver) {
        var output = new LinkedHashMap<String, Object>();
        resolver.resolve(List.of(parent), List.of(output), selection);
        return output;
    }

    private static Long parseId(Object id) {
        try {
            return Long.valueOf(String.valueOf(id));
        } catch (NumberFormatException e) {
            return null;
        }
    }

    private static List<Map<String, Object>> objects(int count) {
        var outputs = new ArrayList<Map<String, Object>>();
        for (int i = 0; i < count; i++) {
            outputs.add(new LinkedHashMap<>());
        }
        return outputs;
    }

    private void resolveBooks(List<Book> books, List<Map<String, Object>> outputs, List<Field> selection) {
        for (var field : selection) {
            var key = field.responseKey();
            switch (field.name()) {
                case "id" -> each(books, outputs, key, book -> String.valueOf(book.id()));
                case "title" -> each(books, outputs, key, Book::title);
                case "year" -> each(books, outputs, key, Book::year);
                case "author" -> {
                    var ids = new LinkedHashSet<Long>();
                    books.forEach(book -> ids.add(book.authorId()));
                    Map<Long, Author> found = ids.isEmpty() ? Map.of() : store.authorsByIds(ids);
                    var children = new ArrayList<Author>();
                    var childOutputs = new ArrayList<Map<String, Object>>();
                    for (int i = 0; i < books.size(); i++) {
                        var author = found.get(books.get(i).authorId());
                        if (author == null) {
                            outputs.get(i).put(key, null);
                        } else {
                            var child = new LinkedHashMap<String, Object>();
                            outputs.get(i).put(key, child);
                            children.add(author);
                            childOutputs.add(child);
                        }
                    }
                    resolveAuthors(children, childOutputs, field.selection());
                }
                default -> throw new IllegalStateException("validated: " + field.name());
            }
        }
    }

    private void resolveAuthors(List<Author> authors, List<Map<String, Object>> outputs, List<Field> selection) {
        for (var field : selection) {
            var key = field.responseKey();
            switch (field.name()) {
                case "id" -> each(authors, outputs, key, author -> String.valueOf(author.id()));
                case "name" -> each(authors, outputs, key, Author::name);
                case "country" -> each(authors, outputs, key, Author::country);
                case "books" -> {
                    var ids = new LinkedHashSet<Long>();
                    authors.forEach(author -> ids.add(author.id()));
                    Map<Long, List<Book>> found = ids.isEmpty() ? Map.of() : store.booksByAuthorIds(ids);
                    var children = new ArrayList<Book>();
                    var childOutputs = new ArrayList<Map<String, Object>>();
                    for (int i = 0; i < authors.size(); i++) {
                        var list = new ArrayList<Map<String, Object>>();
                        for (var book : found.getOrDefault(authors.get(i).id(), List.of())) {
                            var child = new LinkedHashMap<String, Object>();
                            list.add(child);
                            children.add(book);
                            childOutputs.add(child);
                        }
                        outputs.get(i).put(key, list);
                    }
                    resolveBooks(children, childOutputs, field.selection());
                }
                default -> throw new IllegalStateException("validated: " + field.name());
            }
        }
    }

    private static <T> void each(List<T> parents, List<Map<String, Object>> outputs, String key,
            java.util.function.Function<T, Object> value) {
        for (int i = 0; i < parents.size(); i++) {
            outputs.get(i).put(key, value.apply(parents.get(i)));
        }
    }
}
