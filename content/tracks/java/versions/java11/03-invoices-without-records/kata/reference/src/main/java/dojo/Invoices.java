package dojo;

import java.util.List;
import java.util.Objects;

/** Invoices of a Java 11 billing service: compiled with --release 11. */
public final class Invoices {
    private Invoices() {}

    public static String label(Status status) {
        switch (Objects.requireNonNull(status)) {
            case DRAFT:
                return "Draft";
            case SENT:
                return "Sent, awaiting payment";
            case PAID:
                return "Paid";
            case VOID:
                return "Void";
            default:
                throw new IllegalArgumentException("unknown status " + status);
        }
    }

    public static Money total(List<Money> items) {
        if (items.isEmpty()) {
            throw new IllegalArgumentException("an invoice needs at least one item");
        }
        Money total = items.get(0);
        for (int i = 1; i < items.size(); i++) {
            total = total.plus(items.get(i));
        }
        return total;
    }

    public static String render(String customer, List<Money> items, Status status) {
        Money total = total(items);
        StringBuilder out = new StringBuilder();
        out.append("Invoice for ").append(customer).append('\n');
        out.append("Status: ").append(label(status)).append('\n');
        for (int i = 0; i < items.size(); i++) {
            out.append("  ").append(i + 1).append(". ").append(amount(items.get(i))).append('\n');
        }
        out.append("Total: ").append(amount(total)).append('\n');
        return out.toString();
    }

    private static String amount(Money money) {
        long cents = money.cents();
        String sign = cents < 0 ? "-" : "";
        long abs = Math.abs(cents);
        return String.format("%s%d.%02d %s", sign, abs / 100, abs % 100, money.currency());
    }
}
