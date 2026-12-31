package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Modifier;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;

class SessionsGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T08:00:00Z");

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
    final Sessions sessions = new Sessions(Duration.ofMinutes(30), Duration.ofHours(2), clock);

    void pass(int minutes) {
        clock.now = clock.now.plusSeconds(minutes * 60L);
    }

    String who(String id) {
        return sessions.user(id).orElse("nobody");
    }

    @Test
    void ids_nobody_can_guess() {
        Set<String> ids = new HashSet<>();
        for (int i = 0; i < 500; i++) {
            String id = sessions.login("ada", "d" + i);
            assertTrue(id.matches("[A-Za-z0-9_-]{22,}"), id);
            ids.add(id);
        }
        assertEquals(500, ids.size());
        assertEquals("nobody", who("guess"));
        assertEquals("nobody", who(""));
    }

    @Test
    void a_break_that_is_too_long() {
        String id = sessions.login("ada", "phone");
        pass(29);
        assertEquals("ada", who(id));
        pass(29);
        assertEquals("ada", who(id));
        pass(30);
        assertEquals("nobody", who(id));
    }

    @Test
    void the_total_time_ends_every_session() {
        String id = sessions.login("ada", "phone");
        for (int i = 0; i < 5; i++) {
            pass(20);
            assertEquals("ada", who(id));
            id = sessions.renew(id);
        }
        pass(19);
        assertEquals("ada", who(id));
        pass(1);
        assertEquals("nobody", who(id));
    }

    @Test
    void a_new_id_kills_the_old_one() {
        String old = sessions.login("ada", "phone");
        String fresh = sessions.renew(old);
        assertEquals("nobody", who(old));
        assertEquals("ada", who(fresh));
        assertThrows(IllegalArgumentException.class, () -> sessions.renew(old));
        assertEquals(List.of(new Device("phone", clock.now, true)), sessions.devices(fresh));
    }

    @Test
    void the_page_with_all_devices() {
        Instant start = clock.now;
        String phone = sessions.login("ada", "phone");
        sessions.login("bob", "tablet");
        sessions.login("ada", "watch");
        sessions.login("ada", "car");
        pass(10);
        sessions.login("ada", "tv");
        pass(5);
        assertEquals(List.of(new Device("phone", clock.now, true), new Device("tv", start.plusSeconds(600), false),
                new Device("car", start, false), new Device("watch", start, false)), sessions.devices(phone));
        pass(15);
        assertEquals(2, sessions.devices(phone).size(), "car and watch are over");
        assertEquals(List.of(), sessions.devices("guess"));
    }

    @Test
    void logging_out() {
        String phone = sessions.login("ada", "phone");
        String old = sessions.login("ada", "old");
        String bob = sessions.login("bob", "phone");
        sessions.logout(old);
        sessions.logout("guess");
        assertEquals("nobody", who(old));
        assertEquals(0, sessions.logoutOthers(phone));
        assertEquals(0, sessions.logoutOthers(old));
        sessions.login("ada", "a");
        pass(20);
        assertEquals("bob", who(bob));
        assertEquals("ada", who(phone));
        sessions.login("ada", "b");
        pass(15);
        assertEquals(1, sessions.logoutOthers(phone), "a was over already");
        assertEquals("bob", who(bob));
        assertEquals(Optional.of("ada"), sessions.user(phone));
    }

    @Test
    void the_ids_are_not_in_memory() throws ReflectiveOperationException {
        String id = sessions.login("ada", "phone");
        String fresh = sessions.renew(sessions.login("ada", "laptop"));
        for (var field : Sessions.class.getDeclaredFields()) {
            if (!Modifier.isStatic(field.getModifiers())) {
                field.setAccessible(true);
                String text = String.valueOf(field.get(sessions));
                assertFalse(text.contains(id) || text.contains(fresh), "field " + field.getName() + " has an id in it");
            }
        }
    }
}
