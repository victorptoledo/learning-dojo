package dojo;

import java.util.List;

/** What a client wants to see of the books. */
public record BookQuery(List<String> genres, List<Sort> sort, List<String> fields) {
    public record Sort(String field, boolean descending) {}

    public static BookQuery parse(String query) {
        throw new UnsupportedOperationException("todo parse");
    }
}
