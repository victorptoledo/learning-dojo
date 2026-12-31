package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class SessionsTest {
    @Test
    void a_phone_in_the_train() {
        var sessions = new Sessions(Duration.ofMinutes(30), Duration.ofHours(8), Clock.systemUTC());
        String phone = sessions.login("ada", "phone");
        String laptop = sessions.login("ada", "laptop");
        assertEquals(1, sessions.logoutOthers(laptop));
        assertEquals(Optional.empty(), sessions.user(phone));
        assertEquals(Optional.of("ada"), sessions.user(laptop));
    }
}
