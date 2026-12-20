package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.management.ManagementFactory;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class AllocationBudgetGradingTest {

    /** A sink that allocates nothing: it only adds to primitive fields. */
    static final class Totals implements MetricSink {
        long count;
        long sum;
        long nameChars;
        long types;

        @Override
        public void accept(CharSequence line, int nameStart, int nameEnd, long value, char type) {
            count++;
            sum += value;
            nameChars += nameEnd - nameStart;
            types += type;
        }
    }

    private static long allocatedBytes() {
        var bean = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
        return bean.getCurrentThreadAllocatedBytes();
    }

    private static String[] sampleLines() {
        String[] lines = new String[1024];
        for (int i = 0; i < lines.length; i++) {
            lines[i] = switch (i % 8) {
                case 0 -> "http.requests:" + i + "|c";
                case 1 -> "queue.depth:-" + (i % 50) + "|g";
                case 2 -> "db.query_ms:" + (i * 7) + "|t";
                case 3 -> "cache.hits:1|c";
                case 4 -> "Bad.Name:1|c";
                case 5 -> "missing.type:12";
                case 6 -> "too.big:99999999999999999999|c";
                default -> "jvm.gc.pause_ms:" + (i % 13) + "|t";
            };
        }
        return lines;
    }

    @Test
    void parses_valid_lines_exactly() {
        var parser = new MetricParser();
        List<String> seen = new ArrayList<>();
        MetricSink sink = (line, from, to, value, type) ->
                seen.add(line.subSequence(from, to) + "=" + value + type);
        assertTrue(parser.parse("a:0|c", sink));
        assertTrue(parser.parse("api.latency_ms:250|t", sink));
        assertTrue(parser.parse("temp.cpu0:-12|g", sink));
        assertTrue(parser.parse("big:" + Long.MAX_VALUE + "|g", sink));
        assertEquals(List.of("a=0c", "api.latency_ms=250t", "temp.cpu0=-12g", "big=" + Long.MAX_VALUE + "g"), seen);
        assertEquals(0, parser.rejected());
    }

    @Test
    void rejects_malformed_lines_and_counts_them() {
        var parser = new MetricParser();
        var totals = new Totals();
        String[] bad = {"", ":1|c", "name", "name:|c", "name:1", "name:1|", "name:1|x", "name:1|cc",
            "Name:1|c", "na me:1|c", "name:1.5|c", "name:+1|c", "name:--1|c", "name:1|c|", "name::1|c",
            "name:99999999999999999999|c", "name:1c"};
        for (String line : bad) {
            assertFalse(parser.parse(line, totals), line);
        }
        assertEquals(bad.length, parser.rejected());
        assertEquals(0, totals.count);
    }

    @Test
    void parses_any_char_sequence_not_only_strings() {
        var parser = new MetricParser();
        var totals = new Totals();
        StringBuilder reused = new StringBuilder();
        for (int i = 0; i < 10; i++) {
            reused.setLength(0);
            reused.append("orders.placed:").append(i).append("|c");
            assertTrue(parser.parse(reused, totals));
        }
        assertEquals(10, totals.count);
        assertEquals(45, totals.sum);
        assertEquals(10L * "orders.placed".length(), totals.nameChars);
    }

    @Test
    void the_hot_path_allocates_nothing_per_line() {
        String[] lines = sampleLines();
        var parser = new MetricParser();
        var totals = new Totals();
        for (int round = 0; round < 300; round++) {          // warm up: let the JIT compile it
            for (String line : lines) {
                parser.parse(line, totals);
            }
        }
        int measured = 500 * lines.length;
        long before = allocatedBytes();
        for (int round = 0; round < 500; round++) {
            for (String line : lines) {
                parser.parse(line, totals);
            }
        }
        long perLine = (allocatedBytes() - before) / measured;
        assertTrue(perLine < 8, "allocated about " + perLine + " bytes per line; the budget is 0 (under 8 with noise)");
        assertTrue(totals.count > 0);
    }

    @Test
    void a_closed_subscription_is_removed_and_receives_nothing() throws Exception {
        var feed = new PriceFeed();
        AtomicInteger calls = new AtomicInteger();
        AutoCloseable subscription = feed.subscribe(price -> calls.incrementAndGet());
        feed.publish(new Price("ACME", 100));
        subscription.close();
        feed.publish(new Price("ACME", 101));
        assertEquals(1, calls.get());
        assertEquals(0, feed.subscriberCount());
        subscription.close();                              // closing twice is harmless
        assertEquals(0, feed.subscriberCount());
    }

    @Test
    void closing_only_removes_its_own_listener_even_when_one_is_subscribed_twice() throws Exception {
        var feed = new PriceFeed();
        AtomicInteger calls = new AtomicInteger();
        java.util.function.Consumer<Price> listener = price -> calls.incrementAndGet();
        AutoCloseable first = feed.subscribe(listener);
        AutoCloseable second = feed.subscribe(listener);
        first.close();
        feed.publish(new Price("ACME", 1));
        assertEquals(1, calls.get());
        assertEquals(1, feed.subscriberCount());
        second.close();
        assertEquals(0, feed.subscriberCount());
    }

    @Test
    void closed_listeners_can_be_garbage_collected() throws Exception {
        var feed = new PriceFeed();
        List<WeakReference<Object>> refs = new ArrayList<>();
        for (int i = 0; i < 2_000; i++) {
            byte[] payload = new byte[10_000];
            refs.add(new WeakReference<>(payload));
            AutoCloseable subscription = feed.subscribe(price -> payload[0]++);
            subscription.close();
        }
        assertEquals(0, feed.subscriberCount());
        for (int attempt = 0; attempt < 20 && refs.stream().anyMatch(r -> r.get() != null); attempt++) {
            System.gc();
            Thread.sleep(20);
        }
        assertNull(refs.get(0).get(), "a closed listener (and what it captured) must not stay reachable");
        assertTrue(refs.stream().allMatch(r -> r.get() == null), "every closed listener must be collectable");
    }

    @Test
    void history_is_bounded_and_keeps_the_latest_prices_in_order() {
        var feed = new PriceFeed();
        for (int i = 0; i < 1_000_000; i++) {
            feed.publish(new Price("ACME", i));
        }
        List<Price> history = feed.history();
        assertEquals(PriceFeed.HISTORY, history.size());
        assertEquals(new Price("ACME", 999_000), history.get(0));
        assertEquals(new Price("ACME", 999_999), history.get(history.size() - 1));
    }

    @Test
    void history_before_it_fills_has_everything() {
        var feed = new PriceFeed();
        feed.publish(new Price("A", 1));
        feed.publish(new Price("B", 2));
        assertEquals(List.of(new Price("A", 1), new Price("B", 2)), feed.history());
    }
}
