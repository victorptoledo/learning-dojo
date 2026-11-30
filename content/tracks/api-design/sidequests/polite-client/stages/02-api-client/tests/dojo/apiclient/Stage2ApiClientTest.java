package dojo.apiclient;

import static dojo.apiclient.Fakes.response;
import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.apiclient.Fakes.HighestRandom;
import dojo.apiclient.Fakes.RecordingSleeper;
import dojo.apiclient.Fakes.ScriptedTransport;
import dojo.apiclient.Fakes.TestClock;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import org.junit.jupiter.api.Test;

class Stage2ApiClientTest {

    private final ScriptedTransport server = new ScriptedTransport();
    private final Iterator<String> keySource = List.of("key-1", "key-2", "key-3").iterator();
    private final Supplier<String> keys = keySource::next;
    private final ApiClient api = new ApiClient(
            new RetryingClient(server, new TestClock(), new RecordingSleeper(), new HighestRandom()),
            "https://api.example.com/", keys);

    @Test
    void getAsksForJsonAndSaysWhoItIs() {
        server.then(response(200));
        api.get("/v2/orders?status=open");
        assertEquals(new Request("GET", "https://api.example.com/v2/orders?status=open",
                Map.of("Accept", "application/json", "User-Agent", "dojo-client/1.0"), ""), server.requests.get(0));
    }

    @Test
    void eachPostGetsItsOwnKeyAndKeepsItAcrossRetries() {
        server.then(response(503)).then(response(201)).then(response(201));
        api.post("/v2/payments", "{\"amount\":10}");
        api.post("/v2/payments", "{\"amount\":20}");
        assertEquals(3, server.requests.size());
        Request first = server.requests.get(0);
        assertEquals(new Request("POST", "https://api.example.com/v2/payments", Map.of(
                "Accept", "application/json",
                "User-Agent", "dojo-client/1.0",
                "Content-Type", "application/json",
                "Idempotency-Key", "key-1"), "{\"amount\":10}"), first);
        assertEquals(first, server.requests.get(1), "the retry changed the request");
        assertEquals("key-2", server.requests.get(2).header("Idempotency-Key").orElseThrow());
    }

    @Test
    void aDeprecatedEndpointIsReportedOnceWithItsDates() {
        Response old = response(200,
                "Deprecation", "@1780272000",
                "Sunset", "Thu, 31 Dec 2026 23:59:59 GMT",
                "Link", "<https://api.example.com/v2/orders>; rel=\"successor-version\", "
                        + "<https://docs.example.com/migrate>; rel=\"deprecation\"; type=\"text/html\"");
        server.then(old).then(old);
        api.get("/v1/orders");
        api.get("/v1/orders");
        assertEquals(List.of("GET /v1/orders is deprecated since 2026-06-01, sunset 2026-12-31; "
                + "see https://docs.example.com/migrate"), api.deprecations());
    }

    @Test
    void theWarningSaysOnlyWhatTheServerSaid() {
        server.then(response(200, "deprecation", "true"))
                .then(response(201, "Sunset", "Fri, 01 Jan 2027 00:00:00 GMT"))
                .then(response(200, "Deprecation", "@1780272000", "Sunset", "not a date"))
                .then(response(200));
        api.get("/v1/a");
        api.post("/v1/b", "{}");
        api.get("/v1/c");
        api.get("/v2/d");
        assertEquals(List.of(
                "GET /v1/a is deprecated",
                "POST /v1/b ends on 2027-01-01",
                "GET /v1/c is deprecated since 2026-06-01"), api.deprecations());
    }

    @Test
    void theSamePathWithAnotherMethodIsAnotherEndpoint() {
        server.then(response(200, "Deprecation", "true")).then(response(201, "Deprecation", "true"));
        api.get("/v1/items");
        api.post("/v1/items", "{}");
        assertEquals(List.of("GET /v1/items is deprecated", "POST /v1/items is deprecated"), api.deprecations());
    }

    @Test
    void theListIsACopy() {
        server.then(response(200, "Deprecation", "true"));
        api.get("/v1/a");
        List<String> seen = api.deprecations();
        server.then(response(200, "Deprecation", "true"));
        api.get("/v1/b");
        assertEquals(1, seen.size());
    }
}
