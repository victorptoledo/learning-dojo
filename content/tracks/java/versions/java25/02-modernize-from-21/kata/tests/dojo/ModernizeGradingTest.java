package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

class ModernizeGradingTest {
    private static String source(String file) throws IOException {
        return Files.readString(Path.of("src", "main", "java", "dojo", file));
    }

    @Test
    void moving_average_keeps_its_behaviour() {
        assertEquals(List.of(3.0, 5.0, 7.0), Readings.movingAverage(List.of(2, 4, 6, 8), 2));
        assertEquals(List.of(2.0, 3.0, 4.0), Readings.movingAverage(List.of(1, 2, 3, 4, 5), 3));
        assertEquals(List.of(), Readings.movingAverage(List.of(1, 2), 3));
        assertEquals(List.of(), Readings.movingAverage(List.of(), 2));
        assertThrows(IllegalArgumentException.class, () -> Readings.movingAverage(List.of(1), 0));
    }

    @Test
    void parse_all_keeps_its_behaviour() {
        assertEquals(List.of(1, 20, -3), Readings.parseAll(List.of("1", "x", " 20 ", "", "-3", "4.5")));
        assertEquals(List.of(), Readings.parseAll(List.of()));
    }

    @Test
    void the_counter_counts_hits_from_many_virtual_threads() {
        HitCounter counter = new HitCounter();
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < 2_000; i++) {
                String key = i % 2 == 0 ? "even" : "odd";
                executor.submit(() -> counter.hit(key));
            }
        }
        assertEquals(1_000, counter.count("even"));
        assertEquals(1_000, counter.count("odd"));
        assertEquals(0, counter.count("none"));
    }

    @Test
    void structure_moving_average_uses_window_sliding() throws IOException {
        assertTrue(Pattern.compile("\\.gather\\(\\s*(Gatherers\\.)?windowSliding\\s*\\(").matcher(source("Readings.java")).find(),
                "use Gatherers.windowSliding instead of the hand-written loop");
    }

    @Test
    void structure_parse_all_uses_an_unnamed_variable() throws IOException {
        assertTrue(Pattern.compile("catch\\s*\\(\\s*NumberFormatException\\s+_\\s*\\)").matcher(source("Readings.java")).find(),
                "the exception is never read: catch (NumberFormatException _)");
    }

    @Test
    void structure_the_counter_no_longer_needs_a_reentrant_lock() throws IOException {
        String code = source("HitCounter.java");
        assertFalse(code.contains("ReentrantLock"), "the lock only avoided pinning on Java 21; remove it");
        assertTrue(code.contains("synchronized") || code.contains("ConcurrentHashMap"),
                "keep the map safe: synchronized methods or a ConcurrentHashMap");
    }
}
