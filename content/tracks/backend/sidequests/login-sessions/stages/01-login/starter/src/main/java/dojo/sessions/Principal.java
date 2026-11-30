package dojo.sessions;

/** Who an access token belongs to, and through which session. */
public record Principal(String username, String sessionId) {}
