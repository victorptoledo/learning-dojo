package dojo;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Knows who is logged in, and where. */
public class Sessions {
    private static final int ID_BYTES = 32;

    private record Session(String user, String device, Instant started, Instant lastUsed) {}

    private final Duration idle;
    private final Duration total;
    private final Clock clock;
    private final SecureRandom random = new SecureRandom();
    /** The key is the hash of the id. */
    private final Map<String, Session> sessions = new HashMap<>();

    public Sessions(Duration idle, Duration total, Clock clock) {
        this.idle = idle;
        this.total = total;
        this.clock = clock;
    }

    private static String hash(String id) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(id.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private String add(Session session) {
        byte[] bytes = new byte[ID_BYTES];
        random.nextBytes(bytes);
        String id = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        sessions.put(hash(id), session);
        return id;
    }

    /** Forgets the old sessions and marks this one as used. */
    private Optional<Session> use(String id) {
        Instant now = clock.instant();
        sessions.values().removeIf(s -> !now.isBefore(s.lastUsed().plus(idle)) || !now.isBefore(s.started().plus(total)));
        return Optional.ofNullable(sessions.computeIfPresent(hash(id), (key, s) -> new Session(s.user(), s.device(), s.started(), now)));
    }

    public synchronized String login(String user, String device) {
        Instant now = clock.instant();
        return add(new Session(user, device, now, now));
    }

    public synchronized Optional<String> user(String id) {
        return use(id).map(Session::user);
    }

    public synchronized String renew(String id) {
        Session session = use(id).orElseThrow(() -> new IllegalArgumentException("no such session"));
        sessions.remove(hash(id));
        return add(session);
    }

    public synchronized void logout(String id) {
        sessions.remove(hash(id));
    }

    public synchronized List<Device> devices(String id) {
        String current = hash(id);
        return use(id).map(mine -> sessions.entrySet().stream()
                .filter(entry -> entry.getValue().user().equals(mine.user()))
                .map(entry -> new Device(entry.getValue().device(), entry.getValue().lastUsed(), entry.getKey().equals(current)))
                .sorted(Comparator.comparing(Device::current).thenComparing(Device::lastUsed).reversed().thenComparing(Device::name))
                .toList()).orElse(List.of());
    }

    public synchronized int logoutOthers(String id) {
        String current = hash(id);
        return use(id).map(mine -> {
            int before = sessions.size();
            sessions.entrySet().removeIf(entry -> !entry.getKey().equals(current) && entry.getValue().user().equals(mine.user()));
            return before - sessions.size();
        }).orElse(0);
    }
}
