package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.ResourceBundle;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

@Timeout(8)
class OutboxGradingTest {
    private static final Duration LONG = Duration.ofSeconds(5);

    record Entry(System.Logger.Level level, String message, Throwable thrown) {}

    /** Keeps what is logged at INFO and above, and notes messages that were built for nothing. */
    static final class FakeLogger implements System.Logger {
        final List<Entry> entries = new CopyOnWriteArrayList<>();
        final List<String> wasted = new CopyOnWriteArrayList<>();

        @Override
        public String getName() {
            return "fake";
        }

        @Override
        public boolean isLoggable(Level level) {
            return level.getSeverity() >= Level.INFO.getSeverity();
        }

        @Override
        public void log(Level level, ResourceBundle bundle, String message, Throwable thrown) {
            if (isLoggable(level)) {
                entries.add(new Entry(level, message, thrown));
            } else {
                wasted.add(message);
            }
        }

        @Override
        public void log(Level level, ResourceBundle bundle, String format, Object... params) {
            if (isLoggable(level)) {
                entries.add(new Entry(level, format, null));
            } else if (params == null || params.length == 0) {
                wasted.add(format);
            }
        }
    }

    private final FakeLogger logger = new FakeLogger();
    private final List<String> delivered = new CopyOnWriteArrayList<>();

    private static List<String> problems(Map<String, String> env) {
        return assertThrows(SettingsException.class, () -> Settings.fromEnv(env)).problems();
    }

    @Test
    void styles_come_from_an_explicit_map() throws IOException {
        assertEquals("Tea", Styles.named("plain").apply("Tea"));
        assertThrows(IllegalArgumentException.class, () -> Styles.named("fancy"));
        assertThrows(IllegalArgumentException.class, () -> Styles.named("Loud"));
        try (var sources = Files.walk(Path.of("src/main/java"))) {
            for (Path source : sources.filter(Files::isRegularFile).toList()) {
                String code = Files.readString(source);
                assertFalse(code.contains("forName") || code.contains("java.lang.reflect"), source + " uses reflection");
            }
        }
    }

    @Test
    void reads_and_trims_the_settings() {
        assertEquals(new Settings(1, "loud", "abc"),
                Settings.fromEnv(Map.of("PORT", " 1 ", "STYLE", "loud ", "TOKEN", " abc")));
        assertEquals(new Settings(8080, "plain", "abc"),
                Settings.fromEnv(Map.of("PORT", " ", "STYLE", "", "TOKEN", "abc")));
    }

    @Test
    void reports_every_problem_at_once() {
        assertEquals(List.of("PORT: 'abc' is not a port", "STYLE: unknown style 'fancy'", "TOKEN: missing"),
                problems(Map.of("PORT", "abc", "STYLE", "fancy", "TOKEN", "  ")));
        assertEquals(List.of("PORT: '65536' is not a port"), problems(Map.of("PORT", "65536", "TOKEN", "abc")));
        assertEquals(List.of("PORT: '0' is not a port"), problems(Map.of("PORT", "0", "TOKEN", "abc")));
    }

    @Test
    void the_token_stays_secret() {
        assertEquals("Settings[port=8080, style=plain, token=***]", new Settings(8080, "plain", "hunter2").toString());
    }

    @Test
    void delivers_in_order_before_it_closes() throws InterruptedException {
        var outbox = new Outbox(Styles.named("loud"), text -> {
            pause(20);
            delivered.add(text);
        }, logger);
        for (String text : List.of("a", "b", "c")) {
            assertTrue(outbox.send(text));
        }
        assertEquals(0, outbox.close(LONG));
        assertEquals(List.of("A!", "B!", "C!"), delivered);
        assertFalse(outbox.send("d"));
        assertEquals(List.of(), logger.entries);
    }

    @Test
    void a_failure_is_logged_once_with_its_exception() throws InterruptedException {
        var failure = new IllegalStateException("no network");
        var outbox = new Outbox(Styles.named("plain"), text -> {
            if (text.equals("bad")) {
                throw failure;
            }
            delivered.add(text);
        }, logger);
        outbox.send("bad");
        outbox.send("good");
        assertEquals(0, outbox.close(LONG), "a failed text is not a lost one");
        assertEquals(List.of("good"), delivered);
        assertEquals(1, logger.entries.size());
        assertEquals(System.Logger.Level.WARNING, logger.entries.getFirst().level());
        assertSame(failure, logger.entries.getFirst().thrown());
    }

    @Test
    void after_the_grace_period_the_rest_is_lost() throws InterruptedException {
        var started = new CountDownLatch(1);
        var outbox = new Outbox(Styles.named("plain"), text -> {
            if (text.equals("slow")) {
                started.countDown();
                pause(30_000);
            }
            delivered.add(text);
        }, logger);
        for (String text : List.of("first", "slow", "third", "fourth")) {
            outbox.send(text);
        }
        started.await();
        long start = System.nanoTime();
        assertEquals(3, outbox.close(Duration.ofMillis(100)));
        assertTrue(System.nanoTime() - start < 3_000_000_000L, "close must interrupt the worker after the grace period");
        assertEquals(List.of("first"), delivered);
        assertEquals(List.of(), logger.entries, "a lost text is reported by close, not logged as a failure");
    }

    @Test
    void nothing_is_built_for_a_level_that_is_off() throws InterruptedException {
        var outbox = new Outbox(Styles.named("plain"), delivered::add, logger);
        outbox.send("tea");
        outbox.close(LONG);
        assertEquals(List.of("tea"), delivered);
        assertEquals(List.of(), logger.wasted);
    }

    private static void pause(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException e) {
            throw new IllegalStateException("interrupted", e);
        }
    }
}
