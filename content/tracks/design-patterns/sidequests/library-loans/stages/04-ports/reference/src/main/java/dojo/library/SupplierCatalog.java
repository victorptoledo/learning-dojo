package dojo.library;

import java.util.Map;
import java.util.Optional;
import java.util.function.Function;

/** Adapter and anti-corruption layer: the supplier's old system, translated into the library's terms. */
public final class SupplierCatalog implements Catalog {

    private final Function<String, Map<String, String>> legacy;

    public SupplierCatalog(Function<String, Map<String, String>> legacyLookupByIsbn10) {
        this.legacy = legacyLookupByIsbn10;
    }

    @Override
    public Optional<Entry> byIsbn(String isbn13) {
        return Isbn.toIsbn10(isbn13).map(legacy).map(record -> translate(isbn13, record));
    }

    private static Entry translate(String isbn13, Map<String, String> record) {
        String title = record.getOrDefault("TITEL", "").strip();
        if (title.isEmpty()) {
            throw new IllegalStateException("supplier record without a title");
        }
        return new Entry(isbn13.replace("-", ""), title, author(record.getOrDefault("AUTOR", "")), price(record.get("PREIS")));
    }

    static String author(String legacyName) {
        int comma = legacyName.indexOf(',');
        if (comma < 0) {
            return legacyName.strip();
        }
        return (legacyName.substring(comma + 1).strip() + " " + legacyName.substring(0, comma).strip()).strip();
    }

    static long price(String legacyPrice) {
        if (legacyPrice == null || !legacyPrice.strip().matches("\\d+(,\\d{2})? [A-Z]{3}")) {
            throw new IllegalStateException("unreadable price: " + legacyPrice);
        }
        String[] parts = legacyPrice.strip().split(" ");
        if (!parts[1].equals("EUR")) {
            throw new IllegalStateException("unsupported currency " + parts[1]);
        }
        String[] amount = parts[0].split(",");
        long cents = Long.parseLong(amount[0]) * 100;
        return amount.length == 2 ? cents + Long.parseLong(amount[1]) : cents;
    }
}
