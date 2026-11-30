package dojo.apiclient;

import static dojo.apiclient.Fakes.response;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.apiclient.Fakes.HighestRandom;
import dojo.apiclient.Fakes.RecordingSleeper;
import dojo.apiclient.Fakes.ScriptedTransport;
import dojo.apiclient.Fakes.TestClock;
import java.io.UncheckedIOException;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.junit.jupiter.api.Test;

class Stage1RetriesTest {

    private final ScriptedTransport server = new ScriptedTransport();
    private final RecordingSleeper sleeper = new RecordingSleeper();
    private final HighestRandom random = new HighestRandom();
    private final TestClock clock = new TestClock();
    private final RetryingClient client = new RetryingClient(server, clock, sleeper, random);

    private static Duration ms(long millis) {
        return Duration.ofMillis(millis);
    }

    @Test
    void aSuccessIsReturnedAsItIs() {
        Response ok = response(200);
        server.then(ok);
        assertSame(ok, client.send(Request.get("/orders")));
        assertEquals(List.of(), sleeper.sleeps);
    }

    @ParameterizedTest
    @ValueSource(ints = {429, 502, 503, 504})
    void transientStatusesAreRetried(int status) {
        server.then(response(status)).then(response(200));
        assertEquals(200, client.send(Request.get("/orders")).status());
        assertEquals(2, server.requests.size());
    }

    @ParameterizedTest
    @ValueSource(ints = {400, 401, 404, 409, 422, 500, 501})
    void otherErrorsAreNotRetried(int status) {
        server.then(response(status));
        assertEquals(status, client.send(Request.get("/orders")).status());
        assertEquals(1, server.requests.size());
    }

    @Test
    void theBackoffDoublesFrom200MillisecondsWithFullJitter() {
        server.then(response(503)).then(response(503)).then(response(503)).then(response(503));
        assertEquals(503, client.send(Request.get("/orders")).status(), "the last answer is returned");
        assertEquals(4, server.requests.size());
        assertEquals(List.of(201L, 401L, 801L), random.bounds, "a delay is drawn from 0 to the cap, inclusive");
        assertEquals(List.of(ms(200), ms(400), ms(800)), sleeper.sleeps);
    }

    @Test
    void theJitterCanBeZero() {
        RetryingClient lucky = new RetryingClient(server, clock, sleeper, new HighestRandom() {
            @Override
            public long nextLong(long bound) {
                return 0;
            }
        });
        server.then(response(503)).then(response(200));
        lucky.send(Request.get("/orders"));
        assertEquals(List.of(Duration.ZERO), sleeper.sleeps);
    }

    @Test
    void retryAfterInSecondsReplacesTheBackoff() {
        server.then(response(429, "Retry-After", "7")).then(response(200));
        client.send(Request.get("/orders"));
        assertEquals(List.of(Duration.ofSeconds(7)), sleeper.sleeps);
        assertEquals(List.of(), random.bounds);
    }

    @Test
    void retryAfterAsADateIsMeasuredFromTheClock() {
        server.then(response(503, "retry-after", "Tue, 15 Sep 2026 10:00:30 GMT")).then(response(200));
        client.send(Request.get("/orders"));
        assertEquals(List.of(Duration.ofSeconds(30)), sleeper.sleeps);
    }

    @Test
    void aRetryAfterDateInThePastMeansAtOnce() {
        server.then(response(503, "Retry-After", "Tue, 15 Sep 2026 09:00:00 GMT")).then(response(200));
        client.send(Request.get("/orders"));
        assertEquals(List.of(Duration.ZERO), sleeper.sleeps);
    }

    @Test
    void anUnreadableRetryAfterFallsBackToTheBackoff() {
        server.then(response(503, "Retry-After", "soon")).then(response(503, "Retry-After", "-5")).then(response(200));
        client.send(Request.get("/orders"));
        assertEquals(List.of(ms(200), ms(400)), sleeper.sleeps);
    }

    @Test
    void aServerThatAsksForMoreThanAMinuteGetsItsAnswerBack() {
        Response busy = response(503, "Retry-After", "61");
        server.then(busy);
        assertSame(busy, client.send(Request.get("/orders")));
        assertEquals(List.of(), sleeper.sleeps);
        server.then(response(503, "Retry-After", "60")).then(response(200));
        assertEquals(200, client.send(Request.get("/orders")).status());
    }

    @Test
    void networkFailuresAreRetriedAndTheLastOneIsThrown() {
        server.thenFail().then(response(200));
        assertEquals(200, client.send(Request.get("/orders")).status());

        server.thenFail().thenFail().thenFail().thenFail();
        assertThrows(UncheckedIOException.class, () -> client.send(Request.get("/orders")));
        assertEquals(6, server.requests.size());
    }

    @Test
    void postAndPatchAreNotRetriedWithoutAnIdempotencyKey() {
        server.then(response(503)).thenFail();
        assertEquals(503, client.send(new Request("POST", "/payments", Map.of(), "{}")).status());
        assertThrows(UncheckedIOException.class, () -> client.send(new Request("PATCH", "/payments/1", Map.of(), "{}")));
        assertEquals(2, server.requests.size());
        assertEquals(List.of(), sleeper.sleeps);
    }

    @Test
    void aKeyedPostIsRetriedWithTheSameKeyAndBody() {
        Request pay = new Request("POST", "/payments", Map.of("idempotency-key", "k-1"), "{\"amount\":5}");
        server.then(response(502)).then(response(201));
        assertEquals(201, client.send(pay).status());
        assertEquals(List.of(pay, pay), server.requests);
    }

    @Test
    void conflictMeansStillRunningOnlyForAKeyedRequest() {
        Request pay = new Request("POST", "/payments", Map.of("Idempotency-Key", "k-2"), "{}");
        server.then(response(409, "Retry-After", "1")).then(response(201));
        assertEquals(201, client.send(pay).status());
        assertEquals(List.of(Duration.ofSeconds(1)), sleeper.sleeps);
    }

    @Test
    void putAndDeleteAreIdempotentByDefinition() {
        server.then(response(503)).then(response(204)).then(response(504)).then(response(204));
        assertEquals(204, client.send(new Request("PUT", "/orders/1", Map.of(), "{}")).status());
        assertEquals(204, client.send(new Request("DELETE", "/orders/1", Map.of(), "")).status());
    }
}
