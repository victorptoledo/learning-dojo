package dojo.sessions;

import java.time.Clock;
import java.time.Duration;
import java.util.Optional;

/** Logins, token pairs and the sessions behind them. See README.md. */
public final class Auth {

    public static final Duration ACCESS_TTL = Duration.ofMinutes(15);
    public static final Duration REFRESH_TTL = Duration.ofDays(7);
    public static final Duration SESSION_LIFETIME = Duration.ofDays(30);
    public static final int MAX_FAILURES = 5;
    public static final Duration LOCKOUT_WINDOW = Duration.ofMinutes(15);

    private final Users users;
    private final Clock clock;

    public Auth(Users users, Clock clock) {
        this.users = users;
        this.clock = clock;
    }

    public TokenPair login(String username, String password) {
        throw new UnsupportedOperationException("todo: write login");
    }

    public Optional<Principal> authenticate(String accessToken) {
        throw new UnsupportedOperationException("todo: write authenticate");
    }
}
