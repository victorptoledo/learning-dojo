package dojo;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import java.util.stream.Stream;

/** What a client wants to see of the books. */
public record BookQuery(List<String> genres, List<Sort> sort, List<String> fields) {
    private static final Set<String> SORTABLE = Set.of("title", "year", "price");
    private static final List<String> FIELDS = List.of("id", "title", "year", "price", "genre");

    public record Sort(String field, boolean descending) {}

    public static BookQuery parse(String query) {
        Parser parser = new Parser();
        if (query != null && !query.isEmpty()) {
            Stream.of(query.split("&", -1)).forEach(parser::parameter);
        }
        return parser.result();
    }

    private static final class Parser {
        final List<String> mistakes = new ArrayList<>();
        final Set<String> seen = new HashSet<>();
        final List<String> genres = new ArrayList<>();
        final List<Sort> sort = new ArrayList<>();
        final List<String> fields = new ArrayList<>();

        void parameter(String text) {
            String[] parts = text.split("=", 2);
            String name = decode(parts[0]);
            if (!Set.of("genre", "sort", "fields").contains(name)) {
                mistakes.add("unknown parameter: " + name);
                return;
            }
            if (!seen.add(name)) {
                mistakes.add(name + " is there twice");
                return;
            }
            Consumer<String> use = switch (name) {
                case "genre" -> genres::add;
                case "sort" -> this::sort;
                default -> this::field;
            };
            for (String value : (parts.length == 2 ? parts[1] : "").split(",", -1)) {
                if (value.isEmpty()) {
                    mistakes.add(name + " has an empty value");
                } else {
                    use.accept(decode(value));
                }
            }
        }

        void sort(String value) {
            boolean descending = value.startsWith("-");
            String field = descending ? value.substring(1) : value;
            if (!SORTABLE.contains(field)) {
                mistakes.add("cannot sort by " + field);
            } else if (sort.stream().anyMatch(s -> s.field().equals(field))) {
                mistakes.add("sort has " + field + " twice");
            } else {
                sort.add(new Sort(field, descending));
            }
        }

        void field(String field) {
            if (!FIELDS.contains(field)) {
                mistakes.add("unknown field: " + field);
            } else if (fields.contains(field)) {
                mistakes.add("fields has " + field + " twice");
            } else {
                fields.add(field);
            }
        }

        BookQuery result() {
            if (!mistakes.isEmpty()) {
                throw new BadQuery(mistakes);
            }
            if (sort.isEmpty()) {
                sort.add(new Sort("title", false));
            }
            sort.add(new Sort("id", false));
            return new BookQuery(genres, sort, fields.isEmpty() ? FIELDS : fields);
        }

        static String decode(String text) {
            return URLDecoder.decode(text, StandardCharsets.UTF_8);
        }
    }
}
