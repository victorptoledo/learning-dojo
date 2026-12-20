package dojo;

import java.util.List;

/** Invoices of a Java 11 billing service: compiled with --release 11. */
public final class Invoices {
    private Invoices() {}

    public static String label(Status status) {
        throw new UnsupportedOperationException("todo: write label");
    }

    public static Money total(List<Money> items) {
        throw new UnsupportedOperationException("todo: write total");
    }

    public static String render(String customer, List<Money> items, Status status) {
        throw new UnsupportedOperationException("todo: write render");
    }
}
