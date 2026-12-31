package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class HttpCacheGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    final MovingClock clock = new MovingClock();
    final Deque<Response> answers = new ArrayDeque<>();
    final List<String> asked = new ArrayList<>();
    final HttpCache cache = new HttpCache((url, headers) -> {
        asked.add(url + headers);
        return answers.remove();
    }, clock);

    void answer(int status, String body, String... headers) {
        Map<String, String> map = new java.util.HashMap<>();
        for (int i = 0; i < headers.length; i += 2) {
            map.put(headers[i], headers[i + 1]);
        }
        answers.add(new Response(status, map, body));
    }

    void get(String expected) {
        Response response = cache.get("/a");
        assertEquals(expected, response.status() + " " + response.body());
    }

    void pass(int seconds) {
        clock.now = clock.now.plusSeconds(seconds);
    }

    @Test
    void a_304_makes_the_copy_fresh_again() {
        answer(200, "one", "cache-control", "max-age=60", "etag", "\"1\"", "x-kept", "yes");
        answer(304, "", "cache-control", "max-age=10");
        answer(200, "two", "cache-control", "max-age=60", "etag", "\"2\"");
        get("200 one");
        pass(59);
        get("200 one");
        pass(1);
        Response again = cache.get("/a");
        assertEquals(new Response(200, Map.of("cache-control", "max-age=10", "etag", "\"1\"", "x-kept", "yes"), "one"), again);
        pass(9);
        get("200 one");
        pass(1);
        get("200 two");
        assertEquals(List.of("/a{}", "/a{if-none-match=\"1\"}", "/a{if-none-match=\"1\"}"), asked);
    }

    @Test
    void without_an_etag_it_asks_plainly() {
        answer(200, "one", "cache-control", "max-age=5");
        answer(200, "two");
        answer(200, "three");
        get("200 one");
        pass(5);
        get("200 two");
        get("200 three");
        assertEquals(List.of("/a{}", "/a{}", "/a{}"), asked);
    }

    @Test
    void no_store_and_no_cache() {
        answer(200, "one", "cache-control", "No-Cache, max-age=60", "etag", "\"1\"");
        answer(304, "");
        answer(200, "secret", "cache-control", "private, no-store, max-age=60", "etag", "\"2\"");
        answer(200, "four");
        get("200 one");
        get("200 one");
        get("200 secret");
        get("200 four");
        assertEquals("/a{}", asked.getLast(), "the old copy must be gone too");
    }

    @Test
    void the_age_from_another_cache_counts() {
        answer(200, "one", "cache-control", "public,max-age=60", "age", "50");
        answer(200, "two", "cache-control", "max-age=soon", "age", "x");
        answer(200, "three", "cache-control", "max-age=60", "age", "70");
        answer(200, "four");
        get("200 one");
        pass(9);
        get("200 one");
        pass(1);
        get("200 two");
        get("200 three");
        get("200 four");
    }

    @Test
    void errors_and_the_copy() {
        answer(200, "one", "etag", "\"1\"");
        answer(500, "oops", "cache-control", "max-age=60");
        answer(304, "");
        answer(404, "gone", "cache-control", "max-age=60");
        answer(200, "new");
        get("200 one");
        get("500 oops");
        get("200 one");
        get("404 gone");
        get("200 new");
        assertEquals("/a{if-none-match=\"1\"}", asked.get(2), "an error does not touch the copy");
        assertEquals("/a{}", asked.get(4));
    }

    @Test
    void every_url_has_its_own_copy() {
        answer(200, "one", "cache-control", "max-age=60");
        answer(200, "other", "cache-control", "max-age=60");
        get("200 one");
        assertEquals("other", cache.get("/b").body());
        get("200 one");
        assertEquals(2, asked.size());
    }
}
