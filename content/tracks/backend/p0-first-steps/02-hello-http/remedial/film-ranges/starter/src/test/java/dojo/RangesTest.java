package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class RangesTest {
    @Test
    void the_first_hundred_bytes() {
        var headers = Map.of("Accept-Ranges", "bytes", "Content-Length", "100", "Content-Range", "bytes 0-99/1000");
        assertEquals(new Answer(206, 0, 99, headers), Ranges.answer("bytes=0-99", 1000));
    }
}
