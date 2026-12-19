package dojo.library;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Data mappers between rows and domain objects. See README.md. */
public final class Mappers {

    private Mappers() {}

    public static Book book(Map<String, String> row) {
        int available = number(row, "books", "available");
        if (available < 0) {
            throw bad("books", "available is '" + row.get("available") + "'");
        }
        return new Book(text(row, "books", "isbn"), text(row, "books", "title"), available);
    }

    public static Map<String, String> row(Book book) {
        return Map.of("isbn", book.isbn(), "title", book.title(), "available", String.valueOf(book.available()));
    }

    public static Member member(Map<String, String> row, Supplier<List<Loan>> loans) {
        String category = text(row, "members", "category");
        Member.Category parsed;
        try {
            parsed = Member.Category.valueOf(category);
        } catch (IllegalArgumentException e) {
            throw bad("members", "category is '" + category + "'");
        }
        return new Member(text(row, "members", "id"), text(row, "members", "name"), parsed, loans);
    }

    public static Loan loan(Map<String, String> row) {
        String due = text(row, "loans", "due");
        LocalDate date;
        try {
            date = LocalDate.parse(due);
        } catch (DateTimeParseException e) {
            throw bad("loans", "due is '" + due + "'");
        }
        String returned = text(row, "loans", "returned");
        if (!returned.equals("true") && !returned.equals("false")) {
            throw bad("loans", "returned is '" + returned + "'");
        }
        return new Loan(text(row, "loans", "id"), text(row, "loans", "isbn"), text(row, "loans", "member"), date,
                returned.equals("true"));
    }

    private static String text(Map<String, String> row, String table, String column) {
        String value = row.get(column);
        if (value == null) {
            throw bad(table, "no " + column);
        }
        return value;
    }

    private static int number(Map<String, String> row, String table, String column) {
        String value = text(row, table, column);
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            throw bad(table, column + " is '" + value + "'");
        }
    }

    private static IllegalStateException bad(String table, String detail) {
        return new IllegalStateException("bad row in " + table + ": " + detail);
    }
}
