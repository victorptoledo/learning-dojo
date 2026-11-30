package dojo.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** Test doubles shared by every stage: a clock moved by hand and a store that records every call. */
final class Fakes {

    private Fakes() {}

    static final class TestClock extends Clock {
        private volatile Instant now = Instant.parse("2026-05-04T10:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneOffset getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }

        void advance(Duration duration) {
            now = now.plus(duration);
        }
    }

    static final class FakeStore implements ProductStore {
        final Map<String, Product> data = new ConcurrentHashMap<>();
        final List<String> loads = new CopyOnWriteArrayList<>();
        final List<String> saves = new CopyOnWriteArrayList<>();
        private volatile RuntimeException failure;
        private volatile CountDownLatch entered;
        private volatile CountDownLatch release;

        FakeStore with(String id, String name, long priceCents) {
            data.put(id, new Product(id, name, priceCents));
            return this;
        }

        /** The next loads read the data, then wait for {@link #release()} before returning it. */
        void hold() {
            entered = new CountDownLatch(1);
            release = new CountDownLatch(1);
        }

        void awaitEntered() throws InterruptedException {
            if (!entered.await(5, TimeUnit.SECONDS)) {
                throw new AssertionError("no load reached the store");
            }
        }

        void release() {
            CountDownLatch latch = release;
            release = null;
            latch.countDown();
        }

        void failWith(RuntimeException e) {
            failure = e;
        }

        long loadsOf(String id) {
            return loads.stream().filter(id::equals).count();
        }

        @Override
        public Optional<Product> load(String id) {
            loads.add(id);
            Optional<Product> snapshot = Optional.ofNullable(data.get(id));
            CountDownLatch wait = release;
            if (wait != null) {
                entered.countDown();
                try {
                    if (!wait.await(5, TimeUnit.SECONDS)) {
                        throw new AssertionError("the held load was never released");
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    throw new IllegalStateException(e);
                }
            }
            RuntimeException fail = failure;
            if (fail != null) {
                throw fail;
            }
            return snapshot;
        }

        @Override
        public void save(Product product) {
            saves.add(product.id());
            data.put(product.id(), product);
        }
    }
}
