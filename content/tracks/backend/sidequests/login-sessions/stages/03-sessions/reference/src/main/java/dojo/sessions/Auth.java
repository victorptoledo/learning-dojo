package dojo.sessions;

import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Base64;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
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
    public static final int MAX_SESSIONS = 5;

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
        final int order;
        final String username;
        final String device;
        final Instant createdAt;
        Instant lastUsedAt;
        boolean revoked;

        SessionState(String id, int order, String username, String device, Instant createdAt) {
            this.id = id;
            this.order = order;
            this.username = username;
            this.device = device;
            this.createdAt = createdAt;
            this.lastUsedAt = createdAt;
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
    private final Map<String, SessionState> sessions = new LinkedHashMap<>();
    private int nextSession = 1;

    public Auth(Users users, Clock clock) {
        this.users = users;
        this.clock = clock;
    }

    public TokenPair login(String username, String password) {
        return login(username, password, "unknown");
    }

    public TokenPair login(String username, String password, String device) {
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

        SessionState session = new SessionState("s" + nextSession, nextSession, name, device, now);
        nextSession++;
        sessions.put(session.id, session);
        List<SessionState> active = active(name, now);
        if (active.size() > MAX_SESSIONS) {
            active.getLast().revoked = true;
        }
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
        session.lastUsedAt = now;
        return issue(session, now);
    }

    public List<Session> sessions(String username) {
        String name = username.strip().toLowerCase(Locale.ROOT);
        return active(name, clock.instant()).stream()
                .map(s -> new Session(s.id, s.device, s.createdAt, s.lastUsedAt))
                .toList();
    }

    public void logout(String accessToken) {
        sessions.get(principal(accessToken).sessionId()).revoked = true;
    }

    public int logoutEverywhere(String accessToken) {
        Principal principal = principal(accessToken);
        List<SessionState> active = active(principal.username(), clock.instant());
        active.forEach(s -> s.revoked = true);
        return active.size();
    }

    public void revokeSession(String accessToken, String sessionId) {
        Principal principal = principal(accessToken);
        SessionState session = sessionId == null ? null : sessions.get(sessionId);
        if (session == null || !session.username.equals(principal.username())
                || !session.activeAt(clock.instant())) {
            throw new AuthException("session not found");
        }
        session.revoked = true;
    }

    private Principal principal(String accessToken) {
        return authenticate(accessToken).orElseThrow(() -> new AuthException("invalid token"));
    }

    /** Active sessions of a user, most recently used first, ties newest login first. */
    private List<SessionState> active(String username, Instant now) {
        return sessions.values().stream()
                .filter(s -> s.username.equals(username) && s.activeAt(now))
                .sorted(Comparator.comparing((SessionState s) -> s.lastUsedAt)
                        .thenComparingInt(s -> s.order)
                        .reversed())
                .toList();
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
