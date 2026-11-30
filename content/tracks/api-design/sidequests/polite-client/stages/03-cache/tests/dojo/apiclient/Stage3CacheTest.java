package dojo.apiclient;

import static dojo.apiclient.Fakes.response;
import static dojo.apiclient.Fakes.withBody;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.apiclient.Fakes.ScriptedTransport;
import dojo.apiclient.Fakes.TestClock;
import java.time.Duration;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage3CacheTest {

    private final ScriptedTransport server = new ScriptedTransport();
    private final TestClock clock = new TestClock();
    private final CachingClient cache = new CachingClient(server, clock);
    private final Request orders = Request.get("https://api.example.com/orders");

    @Test
    void aFreshResponseIsServedWithoutAskingTheServer() {
        server.then(withBody(200, "[1,2]", "Cache-Control", "max-age=60"));
        assertEquals("[1,2]", cache.send(orders).body());
        clock.advance(Duration.ofSeconds(59));
        assertEquals("[1,2]", cache.send(orders).body());
        assertEquals(1, server.requests.size());
    }

    @Test
    void aStaleResponseWithoutAValidatorIsFetchedAgain() {
        server.then(withBody(200, "old", "Cache-Control", "public, max-age=60"))
                .then(withBody(200, "new", "Cache-Control", "max-age=60"));
        cache.send(orders);
        clock.advance(Duration.ofSeconds(60));
        assertEquals("new", cache.send(orders).body());
        assertEquals(Optional.empty(), server.requests.get(1).header("If-None-Match"));
    }

    @Test
    void theAgeHeaderShortensTheFreshness() {
        server.then(withBody(200, "a", "Cache-Control", "max-age=60", "Age", "50")).then(withBody(200, "b"));
        cache.send(orders);
        clock.advance(Duration.ofSeconds(10));
        assertEquals("b", cache.send(orders).body());
    }

    @Test
    void aStaleResponseWithAnEtagIsRevalidated() {
        server.then(withBody(200, "[1,2]", "Cache-Control", "max-age=10", "ETag", "\"v1\""))
                .then(response(304, "Cache-Control", "max-age=30", "ETag", "\"v1\""));
        cache.send(orders);
        clock.advance(Duration.ofSeconds(10));
        Response revalidated = cache.send(orders);
        assertEquals(200, revalidated.status());
        assertEquals("[1,2]", revalidated.body());
        assertEquals(Optional.of("\"v1\""), server.requests.get(1).header("If-None-Match"));
        assertEquals(Optional.of("max-age=30"), revalidated.header("cache-control"), "the 304's headers were not merged");
        clock.advance(Duration.ofSeconds(29));
        cache.send(orders);
        assertEquals(2, server.requests.size(), "the 304 did not renew the freshness");
    }

    @Test
    void aChangedResourceReplacesTheStoredOne() {
        server.then(withBody(200, "v1", "ETag", "\"1\""))
                .then(withBody(200, "v2", "ETag", "\"2\""))
                .then(response(304));
        cache.send(orders);
        assertEquals("v2", cache.send(orders).body());
        assertEquals("v2", cache.send(orders).body());
        assertEquals(Optional.of("\"2\""), server.requests.get(2).header("If-None-Match"));
    }

    @Test
    void noCacheMeansRevalidateEveryTime() {
        server.then(withBody(200, "x", "Cache-Control", "no-cache, max-age=600", "ETag", "W/\"7\""))
                .then(response(304));
        cache.send(orders);
        assertEquals("x", cache.send(orders).body());
        assertEquals(Optional.of("W/\"7\""), server.requests.get(1).header("If-None-Match"));
    }

    @Test
    void noStoreIsNeverKept() {
        server.then(withBody(200, "secret", "Cache-Control", "private, no-store, max-age=600", "ETag", "\"s\""))
                .then(withBody(200, "secret"));
        cache.send(orders);
        cache.send(orders);
        assertEquals(Optional.empty(), server.requests.get(1).header("If-None-Match"));
    }

    @Test
    void onlyOkResponsesAreKept() {
        server.then(withBody(404, "gone", "Cache-Control", "max-age=60")).then(withBody(200, "back"));
        cache.send(orders);
        assertEquals("back", cache.send(orders).body());
    }

    @Test
    void writesThroughTheCacheDropTheStoredResponse() {
        server.then(withBody(200, "v1", "Cache-Control", "max-age=600"))
                .then(response(204))
                .then(withBody(200, "v2", "Cache-Control", "max-age=600"));
        cache.send(orders);
        cache.send(new Request("PUT", orders.uri(), Map.of(), "[3]"));
        assertEquals("v2", cache.send(orders).body());
        assertEquals("PUT", server.requests.get(1).method());
    }

    @Test
    void aFailedWriteKeepsTheStoredResponse() {
        server.then(withBody(200, "v1", "Cache-Control", "max-age=600")).then(response(503));
        cache.send(orders);
        cache.send(new Request("DELETE", orders.uri(), Map.of(), ""));
        assertEquals("v1", cache.send(orders).body());
        assertEquals(2, server.requests.size());
    }

    @Test
    void urisAreCachedSeparately() {
        server.then(withBody(200, "a", "Cache-Control", "max-age=60")).then(withBody(200, "b", "Cache-Control", "max-age=60"));
        cache.send(Request.get("/a"));
        assertEquals("b", cache.send(Request.get("/a?page=2")).body());
        assertEquals("a", cache.send(Request.get("/a")).body());
    }

    @Test
    void theCacheWorksBehindTheRetries() {
        RetryingClient client = new RetryingClient(cache, clock, duration -> { }, new Fakes.HighestRandom());
        server.then(response(503)).then(withBody(200, "ok", "Cache-Control", "max-age=60"));
        assertEquals("ok", client.send(orders).body());
        assertEquals("ok", client.send(orders).body());
        assertTrue(server.requests.size() == 2);
    }
}
