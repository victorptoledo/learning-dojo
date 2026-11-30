package dojo.apiclient;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.random.RandomGenerator;

/** Test doubles shared by every stage. */
final class Fakes {

    private Fakes() {}

    static final Instant NOW = Instant.parse("2026-09-15T10:00:00Z");

    static Response response(int status, String... headerPairs) {
        return withBody(status, "", headerPairs);
    }

    static Response withBody(int status, String body, String... headerPairs) {
        Map<String, String> headers = new java.util.LinkedHashMap<>();
        for (int i = 0; i < headerPairs.length; i += 2) {
            headers.put(headerPairs[i], headerPairs[i + 1]);
        }
        return new Response(status, headers, body);
    }

    /** Answers from a script, in order; an entry that is an exception is thrown instead. Records every request. */
    static final class ScriptedTransport implements Transport {
        private final Deque<Object> script = new ArrayDeque<>();
        final List<Request> requests = new ArrayList<>();

        ScriptedTransport then(Response response) {
            script.add(response);
            return this;
        }

        ScriptedTransport thenFail() {
            script.add(new UncheckedIOException(new IOException("connection reset")));
            return this;
        }

        @Override
        public Response send(Request request) {
            requests.add(request);
            Object next = script.poll();
            if (next == null) {
                throw new AssertionError("unexpected request " + requests.size() + ": " + request);
            }
            if (next instanceof RuntimeException failure) {
                throw failure;
            }
            return (Response) next;
        }
    }

    static final class RecordingSleeper implements Sleeper {
        final List<Duration> sleeps = new ArrayList<>();

        @Override
        public void sleep(Duration duration) {
            sleeps.add(duration);
        }
    }

    /** Always picks the top of the range asked for, so the backoff caps are visible. */
    static class HighestRandom implements RandomGenerator {
        final List<Long> bounds = new ArrayList<>();

        @Override
        public long nextLong() {
            throw new AssertionError("use nextLong(bound)");
        }

        @Override
        public long nextLong(long bound) {
            bounds.add(bound);
            return bound - 1;
        }
    }

    static final class TestClock extends Clock {
        Instant now = NOW;

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneOffset getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }

        void advance(Duration duration) {
            now = now.plus(duration);
        }
    }
}
