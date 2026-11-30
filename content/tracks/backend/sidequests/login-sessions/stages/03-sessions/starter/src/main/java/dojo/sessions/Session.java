package dojo.sessions;

import java.time.Instant;

/** One active login of a user, as the "your devices" page shows it. */
public record Session(String id, String device, Instant createdAt, Instant lastUsedAt) {}
