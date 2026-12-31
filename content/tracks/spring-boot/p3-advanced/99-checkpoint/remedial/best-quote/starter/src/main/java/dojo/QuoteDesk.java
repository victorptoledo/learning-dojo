package dojo;

import io.micrometer.core.instrument.MeterRegistry;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.Executor;

// todo: make it a bean that gets the quoteExecutor
public class QuoteDesk {
    public QuoteDesk(List<Supplier> suppliers, Executor quoteExecutor, MeterRegistry metrics) {
        // todo
    }

    public Optional<Quote> best(String product) {
        throw new UnsupportedOperationException("todo best");
    }
}
