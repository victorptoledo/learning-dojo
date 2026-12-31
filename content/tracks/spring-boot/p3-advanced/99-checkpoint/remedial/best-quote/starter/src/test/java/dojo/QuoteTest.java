package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;

class QuoteTest {
    record Fixed(String name, long price) implements Supplier {
        @Override
        public long priceCents(String product) {
            return price;
        }
    }

    @Test
    void the_cheapest_wins() {
        try (var threads = Executors.newFixedThreadPool(2)) {
            var desk = new QuoteDesk(List.of(new Fixed("acme", 900), new Fixed("globex", 700)), threads, new SimpleMeterRegistry());
            assertEquals(Optional.of(new Quote("globex", 700)), desk.best("rope"));
        }
    }
}
