package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.util.Map;
import org.junit.jupiter.api.Test;

class HttpCacheTest {
    @Test
    void the_second_time_nobody_asks() {
        int[] asked = {0};
        var cache = new HttpCache((url, headers) -> {
            asked[0]++;
            return new Response(200, Map.of("cache-control", "max-age=60"), "hello");
        }, Clock.systemUTC());
        assertEquals("hello", cache.get("/a").body());
        assertEquals("hello", cache.get("/a").body());
        assertEquals(1, asked[0]);
    }
}
