package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.Optional;

/** Knows who is logged in, and where. */
public class Sessions {
    public Sessions(Duration idle, Duration total, Clock clock) {
        // todo
    }

    public String login(String user, String device) {
        throw new UnsupportedOperationException("todo login");
    }

    public Optional<String> user(String id) {
        throw new UnsupportedOperationException("todo user");
    }

    public String renew(String id) {
        throw new UnsupportedOperationException("todo renew");
    }

    public void logout(String id) {
        throw new UnsupportedOperationException("todo logout");
    }

    public List<Device> devices(String id) {
        throw new UnsupportedOperationException("todo devices");
    }

    public int logoutOthers(String id) {
        throw new UnsupportedOperationException("todo logoutOthers");
    }
}
