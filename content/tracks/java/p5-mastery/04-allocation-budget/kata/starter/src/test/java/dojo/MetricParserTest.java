package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class MetricParserTest {
    @Test
    void parses_a_counter_and_rejects_garbage() {
        var parser = new MetricParser();
        StringBuilder seen = new StringBuilder();
        MetricSink sink = (line, from, to, value, type) ->
                seen.append(line, from, to).append('=').append(value).append(type).append(' ');
        assertTrue(parser.parse("http.requests:12|c", sink));
        assertTrue(parser.parse("queue.depth:-3|g", sink));
        assertFalse(parser.parse("no value here", sink));
        assertEquals("http.requests=12c queue.depth=-3g ", seen.toString());
        assertEquals(1, parser.rejected());
    }
}
