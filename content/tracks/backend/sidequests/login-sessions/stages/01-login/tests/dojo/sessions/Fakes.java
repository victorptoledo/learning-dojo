package dojo.sessions;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Test doubles shared by every stage: a clock moved by hand and a user directory that records its calls. */
final class Fakes {

    static final Instant START = Instant.parse("2026-03-02T09:00:00Z");

    private Fakes() {}

    static final class TestClock extends Clock {
        private Instant now = START;

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneOffset getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(java.time.ZoneId zone) {
            return this;
        }

        void advance(Duration duration) {
            now = now.plus(duration);
        }

        void set(Instant instant) {
            now = instant;
        }
    }

    static final class FakeUsers implements Users {
        private final Map<String, String> passwords = Map.of("ana", "correct horse", "bea", "battery staple");
        final List<String> calls = new ArrayList<>();

        @Override
        public boolean check(String username, String password) {
            calls.add(username);
            return password.equals(passwords.get(username));
        }
    }

    static String reason(Executable call) {
        try {
            call.run();
        } catch (AuthException e) {
            return e.reason();
        }
        throw new AssertionError("expected an AuthException");
    }

    @FunctionalInterface
    interface Executable {
        void run();
    }
}
