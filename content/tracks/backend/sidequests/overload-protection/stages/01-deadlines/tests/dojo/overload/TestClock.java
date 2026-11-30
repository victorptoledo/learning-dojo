package dojo.overload;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;

/** A clock moved by hand, shared by every stage's tests. */
final class TestClock extends Clock {

    private Instant now = Instant.parse("2026-07-01T12:00:00Z");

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

    void advanceMillis(long millis) {
        advance(Duration.ofMillis(millis));
    }

    static String reason(Runnable call) {
        try {
            call.run();
        } catch (Rejected e) {
            return e.reason();
        }
        throw new AssertionError("expected Rejected");
    }
}
