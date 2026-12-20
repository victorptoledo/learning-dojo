package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.orders.PriceQuotes.Offer;
import dojo.orders.PriceQuotes.Result;
import dojo.orders.Suppliers.Supplier;
import dojo.orders.Suppliers.SupplierQuote;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.function.Function;
import org.junit.jupiter.api.Test;

class Stage4ScatterGatherTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    static final List<String> calls = new ArrayList<>();

    static Supplier supplier(String name, Set<String> categories, Function<List<String>, CompletableFuture<List<SupplierQuote>>> answer) {
        return new Supplier() {
            public String name() {
                return name;
            }

            public Set<String> categories() {
                return categories;
            }

            public CompletableFuture<List<SupplierQuote>> quote(List<String> skus) {
                synchronized (calls) {
                    calls.add(name);
                }
                return answer.apply(skus);
            }
        };
    }

    static Supplier answers(String name, SupplierQuote... quotes) {
        return supplier(name, Set.of("books"), skus -> CompletableFuture.completedFuture(List.of(quotes)));
    }

    static Supplier silent(String name) {
        return supplier(name, Set.of("books"), skus -> new CompletableFuture<>());
    }

    static SupplierQuote q(String sku, String price) {
        return new SupplierQuote(sku, price, "EUR");
    }

    @Test
    void pricesAreTranslatedFromTheSuppliersFormat() {
        assertEquals(eur(1250), PriceQuotes.translate(q("a", "12,50")));
        assertEquals(eur(700), PriceQuotes.translate(q("a", "7")));
        assertEquals(eur(5), PriceQuotes.translate(q("a", "0,05")));
        assertNull(PriceQuotes.translate(q("a", "12.50")));
        assertNull(PriceQuotes.translate(q("a", "12,5")));
        assertNull(PriceQuotes.translate(q("a", "-3")));
        assertNull(PriceQuotes.translate(q("a", "")));
        assertNull(PriceQuotes.translate(new SupplierQuote("a", null, "EUR")));
    }

    @Test
    void theBestPricePerSkuWins() {
        PriceQuotes quotes = new PriceQuotes(List.of(
                answers("Livraria Sul", q("dune", "12,50"), q("emma", "9,00")),
                answers("Bookhouse", q("dune", "11,90"), q("emma", "9,00"), q("ulysses", "20"))), Duration.ofSeconds(1));
        Result r = quotes.gather("books", List.of("dune", "emma", "ulysses", "odyssey"), "EUR");
        assertEquals(Map.of("dune", new Offer("dune", "Bookhouse", eur(1190)), "emma", new Offer("emma", "Bookhouse", eur(900)),
                "ulysses", new Offer("ulysses", "Bookhouse", eur(2000))), r.best());
        assertEquals(List.of("odyssey"), r.missing());
        assertEquals(List.of("Bookhouse", "Livraria Sul"), r.answered());
    }

    @Test
    void onlySuppliersOfTheCategoryAreAsked() {
        calls.clear();
        PriceQuotes quotes = new PriceQuotes(List.of(
                answers("Bookhouse", q("dune", "10")),
                supplier("Toyland", Set.of("toys"), skus -> CompletableFuture.completedFuture(List.of(q("dune", "1")))),
                supplier("Megastore", Set.of("toys", "books"), skus -> CompletableFuture.completedFuture(List.of(q("dune", "9,99"))))),
                Duration.ofSeconds(1));
        Result r = quotes.gather("books", List.of("dune"), "EUR");
        assertEquals(new Offer("dune", "Megastore", eur(999)), r.best().get("dune"));
        assertEquals(List.of("Bookhouse", "Megastore"), r.answered());
        assertTrue(!calls.contains("Toyland"));
    }

    @Test
    void slowAndBrokenSuppliersDoNotStopTheOthers() {
        PriceQuotes quotes = new PriceQuotes(List.of(
                silent("Slowpoke"),
                supplier("Crashes", Set.of("books"), skus -> CompletableFuture.failedFuture(new IllegalStateException("503"))),
                supplier("Throws", Set.of("books"), skus -> {
                    throw new IllegalStateException("connection refused");
                }),
                answers("Bookhouse", q("dune", "11,90"))), Duration.ofMillis(200));
        Result r = quotes.gather("books", List.of("dune"), "EUR");
        assertEquals(List.of("Bookhouse"), r.answered());
        assertEquals(List.of("Slowpoke"), r.timedOut());
        assertEquals(List.of("Crashes", "Throws"), r.failed());
        assertEquals(eur(1190), r.best().get("dune").price());
    }

    @Test
    void suppliersAreAskedAtTheSameTime() {
        PriceQuotes quotes = new PriceQuotes(List.of(silent("A"), silent("B"), silent("C"), answers("D", q("dune", "5"))),
                Duration.ofMillis(300));
        long start = System.nanoTime();
        Result r = quotes.gather("books", List.of("dune"), "EUR");
        long millis = (System.nanoTime() - start) / 1_000_000;
        assertEquals(List.of("A", "B", "C"), r.timedOut());
        assertTrue(millis >= 250 && millis < 800, "took " + millis + " ms; asking one by one would take 900");
    }

    @Test
    void quotesThatCannotBeReadAreReportedNotUsed() {
        PriceQuotes quotes = new PriceQuotes(List.of(
                answers("Bookhouse", q("dune", "11.90"), new SupplierQuote("emma", "8", "USD"), q("emma", "9"), q("other", "1"))),
                Duration.ofSeconds(1));
        Result r = quotes.gather("books", List.of("dune", "emma"), "EUR");
        assertEquals(List.of("Bookhouse: dune", "Bookhouse: emma"), r.rejected());
        assertEquals(Map.of("emma", new Offer("emma", "Bookhouse", eur(900))), r.best());
        assertEquals(List.of("dune"), r.missing());
        assertThrows(IllegalArgumentException.class, () -> new PriceQuotes(List.of(), Duration.ZERO));
        Result none = new PriceQuotes(List.of(), Duration.ofSeconds(1)).gather("books", List.of("b", "a"), "EUR");
        assertEquals(List.of("a", "b"), none.missing());
        assertEquals(List.of(), none.answered());
    }
}
