package dojo;

import io.micrometer.core.instrument.MeterRegistry;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.Executor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Service;

@Service
public class QuoteDesk {
    private final List<Supplier> suppliers;
    private final Executor executor;
    private final MeterRegistry metrics;

    public QuoteDesk(List<Supplier> suppliers, @Qualifier("quoteExecutor") Executor quoteExecutor, MeterRegistry metrics) {
        this.suppliers = suppliers;
        this.executor = quoteExecutor;
        this.metrics = metrics;
    }

    public Optional<Quote> best(String product) {
        List<CompletableFuture<Quote>> calls = suppliers.stream().map(supplier -> ask(supplier, product)).toList();
        return calls.stream()
                .map(CompletableFuture::join)
                .filter(Objects::nonNull)
                .min(Comparator.comparingLong(Quote::priceCents).thenComparing(Quote::supplier));
    }

    /** The quote, or null when the supplier failed or was too slow. */
    private CompletableFuture<Quote> ask(Supplier supplier, String product) {
        return CompletableFuture.supplyAsync(() -> call(supplier, product), executor)
                .orTimeout(300, TimeUnit.MILLISECONDS)
                .handle((quote, error) -> {
                    String result = error == null ? "ok" : error instanceof TimeoutException ? "timeout" : "error";
                    metrics.counter("supplier.answers", "supplier", supplier.name(), "result", result).increment();
                    return quote;
                });
    }

    private static Quote call(Supplier supplier, String product) {
        try {
            return new Quote(supplier.name(), supplier.priceCents(product));
        } catch (Exception e) {
            throw new CompletionException(e);
        }
    }
}
