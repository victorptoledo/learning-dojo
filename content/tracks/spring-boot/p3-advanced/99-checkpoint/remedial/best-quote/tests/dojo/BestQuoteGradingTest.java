package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Import;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;

@Timeout(30)
class BestQuoteGradingTest {
    interface Price {
        long get() throws Exception;
    }

    record Shop(String name, Price price) implements Supplier {
        @Override
        public long priceCents(String product) throws Exception {
            return price.get();
        }
    }

    @Configuration
    @Import({AsyncConfig.class, QuoteDesk.class})
    static class App {}

    interface Check {
        void run(QuoteDesk desk, MeterRegistry metrics, ThreadPoolTaskExecutor executor) throws Exception;
    }

    static void with(Check check, Shop... shops) {
        var app = new ApplicationContextRunner().withUserConfiguration(App.class).withBean(MeterRegistry.class, SimpleMeterRegistry::new);
        for (Shop shop : shops) {
            app = app.withBean(shop.name(), Supplier.class, () -> shop);
        }
        app.run(context -> check.run(context.getBean(QuoteDesk.class), context.getBean(MeterRegistry.class),
                context.getBean("quoteExecutor", ThreadPoolTaskExecutor.class)));
    }

    static long never() throws InterruptedException {
        Thread.sleep(Duration.ofSeconds(2));
        return 1;
    }

    static Set<String> counts(MeterRegistry metrics) {
        return metrics.find("supplier.answers").counters().stream()
                .map(c -> c.getId().getTag("supplier") + " " + c.getId().getTag("result") + " " + (long) c.count())
                .collect(Collectors.toSet());
    }

    @Test
    void the_pool_has_limits() {
        with((desk, metrics, executor) -> {
            assertEquals(List.of(4, 4, 20), List.of(executor.getCorePoolSize(), executor.getMaxPoolSize(), executor.getQueueCapacity()));
            assertEquals("quote-", executor.getThreadNamePrefix());
        });
    }

    @Test
    void all_suppliers_are_asked_at_the_same_time_on_the_pool() {
        CountDownLatch together = new CountDownLatch(3);
        Set<String> threads = ConcurrentHashMap.newKeySet();
        Price price = () -> {
            threads.add(Thread.currentThread().getName());
            together.countDown();
            if (!together.await(5, TimeUnit.SECONDS)) {
                throw new IllegalStateException("alone");
            }
            return 500;
        };
        with((desk, metrics, executor) -> {
            assertEquals(Optional.of(new Quote("a", 500)), desk.best("rope"), "the others were not asked while the first one was waiting");
            assertEquals(3, threads.size());
            assertTrue(threads.stream().allMatch(name -> name.startsWith("quote-")), threads.toString());
        }, new Shop("c", price), new Shop("a", price), new Shop("b", price));
    }

    @Test
    void a_failure_and_a_slow_supplier_are_left_out() {
        with((desk, metrics, executor) -> {
            assertEquals(Optional.of(new Quote("good", 800)), desk.best("rope"));
            assertEquals(Set.of("good ok 1", "broken error 1", "slow timeout 1"), counts(metrics));
        }, new Shop("broken", () -> {
            throw new java.io.IOException("no line");
        }), new Shop("slow", BestQuoteGradingTest::never), new Shop("good", () -> 800));
    }

    @Test
    void nobody_answers_or_nobody_is_there() {
        with((desk, metrics, executor) -> assertEquals(Optional.empty(), desk.best("rope")),
                new Shop("broken", () -> {
                    throw new IllegalStateException("closed");
                }));
        with((desk, metrics, executor) -> assertEquals(Optional.empty(),
                new QuoteDesk(List.of(), executor, metrics).best("rope")));
    }

    @Test
    void the_product_is_not_a_tag() {
        with((desk, metrics, executor) -> {
            for (String product : List.of("rope", "tent", "lamp")) {
                desk.best(product);
            }
            assertEquals(Set.of("only ok 3"), counts(metrics));
            Counter counter = metrics.find("supplier.answers").counter();
            assertEquals(2, counter.getId().getTags().size());
        }, new Shop("only", () -> 100));
    }
}
