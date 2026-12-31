package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.Set;
import org.junit.jupiter.api.Test;

class EdgeGradingTest {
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
    int fetches;
    int maxAge = 60;
    boolean down;
    final Edge edge = new Edge(path -> {
        fetches++;
        if (down) {
            throw new IllegalStateException("origin is down");
        }
        return new Origin.Answer(path + fetches, maxAge, Set.of(path.startsWith("/shoe") ? "shoes" : "other", "all"));
    }, clock);

    void get(String expected, String path) {
        Edge.Reply reply = edge.get(path);
        assertEquals(expected, reply.source() + " " + reply.body());
    }

    void pass(long seconds) {
        clock.now = clock.now.plusSeconds(seconds);
    }

    @Test
    void a_copy_gets_old() {
        get("MISS /a1", "/a");
        pass(59);
        get("HIT /a1", "/a");
        pass(1);
        get("MISS /a2", "/a");
        pass(59);
        get("HIT /a2", "/a");
        get("MISS /b3", "/b");
    }

    @Test
    void what_must_not_be_kept() {
        maxAge = 0;
        get("MISS /a1", "/a");
        get("MISS /a2", "/a");
        maxAge = 60;
        get("MISS /a3", "/a");
        pass(60);
        maxAge = 0;
        get("MISS /a4", "/a");
        down = true;
        assertThrows(IllegalStateException.class, () -> edge.get("/a"), "the copy /a3 must be gone");
    }

    @Test
    void an_old_page_is_better_than_an_error() {
        get("MISS /a1", "/a");
        down = true;
        pass(60);
        get("STALE /a1", "/a");
        pass(3599);
        get("STALE /a1", "/a");
        pass(1);
        assertThrows(IllegalStateException.class, () -> edge.get("/a"));
        down = false;
        get("MISS /a5", "/a");
        get("HIT /a5", "/a");
    }

    @Test
    void errors_are_not_kept() {
        down = true;
        assertThrows(IllegalStateException.class, () -> edge.get("/a"));
        down = false;
        get("MISS /a2", "/a");
    }

    @Test
    void purging_by_tag() {
        for (String path : new String[] {"/shoe1", "/shoe2", "/hat"}) {
            edge.get(path);
        }
        assertEquals(2, edge.purge("shoes"));
        assertEquals(0, edge.purge("shoes"));
        get("HIT /hat3", "/hat");
        get("MISS /shoe14", "/shoe1");
        assertEquals(2, edge.purge("all"));
        down = true;
        assertThrows(IllegalStateException.class, () -> edge.get("/hat"), "a purged copy came back");
    }

    @Test
    void the_hit_ratio() {
        assertEquals(0, edge.hitRatio());
        edge.get("/a");
        assertEquals(0, edge.hitRatio());
        edge.get("/a");
        assertEquals(0.5, edge.hitRatio());
        pass(60);
        down = true;
        edge.get("/a");
        assertThrows(IllegalStateException.class, () -> edge.get("/b"));
        edge.get("/a");
        assertEquals(0.75, edge.hitRatio());
    }
}
