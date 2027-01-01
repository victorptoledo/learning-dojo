package dojo;

import static dojo.Operation.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Locale;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class LatencyGradingTest {
    private static Step step(Operation operation, long count) {
        return new Step(operation, count);
    }

    @Test
    void cost_adds_count_times_latency() {
        assertEquals(1_000, Latency.costNs(List.of(step(RAM, 10))), 1e-6);
        assertEquals(3 + 8 + 15, Latency.costNs(List.of(step(L1, 3), step(L2, 2), step(L3, 1))), 1e-6);
        assertEquals(3, Latency.costNs(List.of(step(CPU_CYCLE, 10))), 1e-6);
    }

    @Test
    void repeated_operations_add_up() {
        assertEquals(30_000_100, Latency.costNs(List.of(step(DISK_SEEK, 1), step(RAM, 1), step(DISK_SEEK, 2))), 1e-6);
    }

    @Test
    void counts_are_not_limited_to_32_bits() {
        assertEquals(5e11, Latency.costNs(List.of(step(RAM, 5_000_000_000L))), 1);
    }

    @Test
    void an_empty_plan_costs_nothing() {
        assertEquals(0, Latency.costNs(List.of()));
        assertEquals(0, Latency.costNs(List.of(step(TRANSATLANTIC_ROUND_TRIP, 0))));
    }

    @Test
    void a_step_rejects_a_negative_count() {
        assertThrows(IllegalArgumentException.class, () -> step(RAM, -1));
    }

    @Test
    void the_table_is_unchanged() {
        assertEquals(100, RAM.ns());
        assertEquals(500_000, DC_ROUND_TRIP.ns());
    }

    @ParameterizedTest
    @CsvSource({
        "0, 0 ns", "0.3, 0.3 ns", "1, 1 ns", "15, 15 ns", "999, 999 ns", "999.7, 1 µs", "1000, 1 µs",
        "1500, 1.5 µs", "123456, 123 µs", "999700, 1 ms", "2000000, 2 ms", "150000000, 150 ms",
        "1234567890, 1.23 s", "61000000000, 61 s", "12345000000000, 12300 s",
    })
    void human_units(double ns, String text) {
        assertEquals(text, Latency.human(ns));
    }

    @Test
    void human_does_not_depend_on_the_locale() {
        Locale before = Locale.getDefault();
        try {
            Locale.setDefault(Locale.GERMANY);
            assertEquals("1.5 µs", Latency.human(1500));
        } finally {
            Locale.setDefault(before);
        }
    }

    @Test
    void human_rejects_negative_durations() {
        assertThrows(IllegalArgumentException.class, () -> Latency.human(-1));
    }

    @Test
    void the_bottleneck_and_its_share() {
        Bottleneck found = Latency.bottleneck(List.of(step(DC_ROUND_TRIP, 200), step(RAM, 5_000)));
        assertEquals(DC_ROUND_TRIP, found.operation());
        assertEquals(100_000_000 / 100_500_000.0, found.share(), 1e-9);
    }

    @Test
    void the_bottleneck_adds_repeats() {
        Bottleneck found = Latency.bottleneck(
                List.of(step(SSD_READ_4K, 3), step(DC_ROUND_TRIP, 1), step(SSD_READ_4K, 3)));
        assertEquals(SSD_READ_4K, found.operation());
        assertEquals(600_000 / 1_100_000.0, found.share(), 1e-9);
    }

    @Test
    void on_a_tie_the_first_operation_wins() {
        assertEquals(new Bottleneck(L2, 0.5), Latency.bottleneck(List.of(step(L2, 25), step(RAM, 1))));
        assertEquals(new Bottleneck(RAM, 0.5), Latency.bottleneck(List.of(step(RAM, 1), step(L2, 25))));
    }

    @Test
    void a_plan_that_costs_nothing_has_no_bottleneck() {
        assertThrows(IllegalArgumentException.class, () -> Latency.bottleneck(List.of()));
        assertThrows(IllegalArgumentException.class, () -> Latency.bottleneck(List.of(step(RAM, 0))));
    }

    @Test
    void n_plus_one_versus_one_query() {
        double many = Latency.costNs(List.of(step(DC_ROUND_TRIP, 200)));
        double one = Latency.costNs(List.of(step(DC_ROUND_TRIP, 1), step(RAM, 200)));
        assertEquals("100 ms", Latency.human(many));
        assertEquals("520 µs", Latency.human(one));
        assertTrue(many / one > 100);
    }
}
