package dojo.library;

import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Data mappers between rows and domain objects. See README.md. */
public final class Mappers {

    private Mappers() {}

    public static Book book(Map<String, String> row) {
        throw new UnsupportedOperationException("todo: write book");
    }

    public static Map<String, String> row(Book book) {
        throw new UnsupportedOperationException("todo: write row");
    }

    public static Member member(Map<String, String> row, Supplier<List<Loan>> loans) {
        throw new UnsupportedOperationException("todo: write member");
    }

    public static Loan loan(Map<String, String> row) {
        throw new UnsupportedOperationException("todo: write loan");
    }
}
