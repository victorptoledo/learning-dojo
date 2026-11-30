package dojo.sessions;

import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Base64;
import java.util.Deque;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;

/** Logins, token pairs and the sessions behind them. See README.md. */
public final class Auth {

    public static final Duration ACCESS_TTL = Duration.ofMinutes(15);
    public static final Duration REFRESH_TTL = Duration.ofDays(7);
    public static final Duration SESSION_LIFETIME = Duration.ofDays(30);
    public static final int MAX_FAILURES = 5;
    public static final Duration LOCKOUT_WINDOW = Duration.ofMinutes(15);

    private record AccessToken(String sessionId, Instant expiresAt) {}

    private static final class RefreshToken {
        final String sessionId;
        final Instant expiresAt;
        boolean used;

        RefreshToken(String sessionId, Instant expiresAt) {
            this.sessionId = sessionId;
            this.expiresAt = expiresAt;
        }
    }

    private static final class SessionState {
        final String id;
        final String username;
        final Instant createdAt;
        boolean revoked;

        SessionState(String id, String username, Instant createdAt) {
            this.id = id;
            this.username = username;
            this.createdAt = createdAt;
        }

        boolean activeAt(Instant now) {
            return !revoked && now.isBefore(createdAt.plus(SESSION_LIFETIME));
        }
    }

    private final Users users;
    private final Clock clock;
    private final SecureRandom random = new SecureRandom();
    private final Map<String, Deque<Instant>> failures = new HashMap<>();
    private final Map<String, AccessToken> accessTokens = new HashMap<>();
    private final Map<String, RefreshToken> refreshTokens = new HashMap<>();
    private final Map<String, SessionState> sessions = new HashMap<>();
    private int nextSession = 1;

    public Auth(Users users, Clock clock) {
        this.users = users;
        this.clock = clock;
    }

    public TokenPair login(String username, String password) {
        if (username == null || password == null) {
            throw new AuthException("invalid credentials");
        }
        String name = username.strip().toLowerCase(Locale.ROOT);
        Instant now = clock.instant();
        Deque<Instant> recent = failures.computeIfAbsent(name, key -> new ArrayDeque<>());
        while (!recent.isEmpty() && !now.isBefore(recent.peekFirst().plus(LOCKOUT_WINDOW))) {
            recent.removeFirst();
        }
        if (recent.size() >= MAX_FAILURES) {
            throw new AuthException("locked");
        }
        if (!users.check(name, password)) {
            recent.addLast(now);
            throw new AuthException("invalid credentials");
        }
        recent.clear();

        SessionState session = new SessionState("s" + nextSession, name, now);
        nextSession++;
        sessions.put(session.id, session);
        return issue(session, now);
    }

    public Optional<Principal> authenticate(String accessToken) {
        if (accessToken == null) {
            return Optional.empty();
        }
        AccessToken token = accessTokens.get(accessToken);
        Instant now = clock.instant();
        if (token == null || !now.isBefore(token.expiresAt())) {
            return Optional.empty();
        }
        SessionState session = sessions.get(token.sessionId());
        if (!session.activeAt(now)) {
            return Optional.empty();
        }
        return Optional.of(new Principal(session.username, session.id));
    }

    public TokenPair refresh(String refreshToken) {
        RefreshToken token = refreshToken == null ? null : refreshTokens.get(refreshToken);
        if (token == null) {
            throw new AuthException("invalid token");
        }
        SessionState session = sessions.get(token.sessionId);
        if (session.revoked) {
            throw new AuthException("session revoked");
        }
        if (token.used) {
            session.revoked = true;
            throw new AuthException("reuse detected");
        }
        Instant now = clock.instant();
        if (!now.isBefore(token.expiresAt)) {
            throw new AuthException("expired");
        }
        token.used = true;
        return issue(session, now);
    }

    private TokenPair issue(SessionState session, Instant now) {
        String access = newToken();
        String refresh = newToken();
        Instant accessExpiresAt = now.plus(ACCESS_TTL);
        Instant sessionEnd = session.createdAt.plus(SESSION_LIFETIME);
        Instant refreshExpiresAt = now.plus(REFRESH_TTL);
        if (refreshExpiresAt.isAfter(sessionEnd)) {
            refreshExpiresAt = sessionEnd;
        }
        accessTokens.put(access, new AccessToken(session.id, accessExpiresAt));
        refreshTokens.put(refresh, new RefreshToken(session.id, refreshExpiresAt));
        return new TokenPair(access, refresh, accessExpiresAt, refreshExpiresAt);
    }

    private String newToken() {
        byte[] bytes = new byte[32];
        random.nextBytes(bytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }
}
