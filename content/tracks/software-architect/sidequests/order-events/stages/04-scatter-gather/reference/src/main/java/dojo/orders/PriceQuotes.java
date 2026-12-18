package dojo.orders;

import dojo.orders.Suppliers.Supplier;
import dojo.orders.Suppliers.SupplierQuote;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.regex.Pattern;

/** Scatter-gather: asks every supplier of a category at once and keeps the best price per SKU. See README.md. */
public final class PriceQuotes {

    /** The best offer for one SKU. */
    public record Offer(String sku, String supplier, Money price) {}

    /** What one round of asking produced. */
    public record Result(Map<String, Offer> best, List<String> missing, List<String> answered,
            List<String> timedOut, List<String> failed, List<String> rejected) {}

    private static final Pattern PRICE = Pattern.compile("\\d+(,\\d{2})?");

    private final List<Supplier> suppliers;
    private final Duration timeout;

    public PriceQuotes(List<Supplier> suppliers, Duration timeout) {
        if (timeout.isNegative() || timeout.isZero()) {
            throw new IllegalArgumentException("the timeout must be positive");
        }
        this.suppliers = List.copyOf(suppliers);
        this.timeout = timeout;
    }

    /** Translates a supplier's price, such as "12,50" or "7", into money; null if it is not a price. */
    public static Money translate(SupplierQuote quote) {
        if (quote.price() == null || quote.currency() == null || !PRICE.matcher(quote.price()).matches()) {
            return null;
        }
        String[] parts = quote.price().split(",");
        long cents = Long.parseLong(parts[0]) * 100 + (parts.length == 2 ? Long.parseLong(parts[1]) : 0);
        return new Money(cents, quote.currency());
    }

    public Result gather(String category, List<String> skus, String currency) {
        List<Supplier> asked = suppliers.stream()
                .filter(s -> s.categories().contains(category))
                .sorted(Comparator.comparing(Supplier::name))
                .toList();
        List<CompletableFuture<List<SupplierQuote>>> futures = new ArrayList<>();
        for (Supplier supplier : asked) {
            CompletableFuture<List<SupplierQuote>> future;
            try {
                future = supplier.quote(List.copyOf(skus));
            } catch (RuntimeException e) {
                future = CompletableFuture.failedFuture(e);
            }
            futures.add(future.orTimeout(timeout.toMillis(), TimeUnit.MILLISECONDS));
        }
        CompletableFuture.allOf(futures.stream().map(f -> f.exceptionally(e -> null)).toArray(CompletableFuture[]::new)).join();

        Map<String, Offer> best = new TreeMap<>();
        List<String> answered = new ArrayList<>();
        List<String> timedOut = new ArrayList<>();
        List<String> failed = new ArrayList<>();
        List<String> rejected = new ArrayList<>();
        for (int i = 0; i < asked.size(); i++) {
            String name = asked.get(i).name();
            List<SupplierQuote> quotes;
            try {
                quotes = futures.get(i).join();
            } catch (RuntimeException e) {
                Throwable cause = e.getCause() == null ? e : e.getCause();
                (cause instanceof TimeoutException ? timedOut : failed).add(name);
                continue;
            }
            answered.add(name);
            for (SupplierQuote quote : quotes == null ? List.<SupplierQuote>of() : quotes) {
                if (!skus.contains(quote.sku())) {
                    continue;
                }
                Money price = translate(quote);
                if (price == null || !price.currency().equals(currency)) {
                    rejected.add(name + ": " + quote.sku());
                    continue;
                }
                Offer current = best.get(quote.sku());
                if (current == null || price.cents() < current.price().cents()) {
                    best.put(quote.sku(), new Offer(quote.sku(), name, price));
                }
            }
        }
        List<String> missing = new ArrayList<>(new TreeSet<>(skus));
        missing.removeAll(best.keySet());
        return new Result(best, missing, answered, timedOut, failed, rejected);
    }
}
