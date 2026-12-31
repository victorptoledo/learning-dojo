package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class RangesGradingTest {
    static void part(String range, long size, long from, long to) {
        assertEquals(new Answer(206, from, to, Map.of("Accept-Ranges", "bytes", "Content-Length", "" + (to - from + 1),
                "Content-Range", "bytes " + from + "-" + to + "/" + size)), Ranges.answer(range, size), range);
    }

    static void whole(String range, long size) {
        assertEquals(new Answer(200, 0, size - 1, Map.of("Accept-Ranges", "bytes", "Content-Length", "" + size)), Ranges.answer(range, size), range);
    }

    static void nothing(String range, long size) {
        assertEquals(new Answer(416, 0, -1, Map.of("Accept-Ranges", "bytes", "Content-Length", "0", "Content-Range", "bytes */" + size)),
                Ranges.answer(range, size), range);
    }

    @Test
    void from_here_to_there() {
        part("bytes=0-0", 1000, 0, 0);
        part("bytes=1000-1999", 5000, 1000, 1999);
        part("bytes=999-", 1000, 999, 999);
        part("bytes=0-", 1000, 0, 999);
        part("bytes=900-5000", 1000, 900, 999);
    }

    @Test
    void the_last_bytes() {
        part("bytes=-500", 2000, 1500, 1999);
        part("bytes=-1", 2000, 1999, 1999);
        part("bytes=-5000", 2000, 0, 1999);
    }

    @Test
    void no_such_bytes() {
        nothing("bytes=1000-", 1000);
        nothing("bytes=5000-6000", 1000);
        nothing("bytes=-0", 1000);
        nothing("bytes=0-", 0);
        nothing("bytes=-5", 0);
    }

    @Test
    void the_whole_file() {
        for (String range : new String[] {null, "", "seconds=1-2", "bytes=0-1,5-6", "bytes=9-5", "bytes=-", "bytes=a-b", "bytes 0-5", "bytes=--5"}) {
            whole(range, 1000);
        }
        whole(null, 0);
    }

    @Test
    void very_large_numbers() {
        part("bytes=5-99999999999999999999999", 1000, 5, 999);
        part("bytes=-99999999999999999999999", 1000, 0, 999);
        nothing("bytes=99999999999999999999999-", 1000);
        part("bytes=3000000000-", 5_000_000_000L, 3_000_000_000L, 4_999_999_999L);
    }
}
