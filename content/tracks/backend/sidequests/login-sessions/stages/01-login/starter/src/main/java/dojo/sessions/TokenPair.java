package dojo.sessions;

import java.time.Instant;

/** What a login or a refresh hands to the client. */
public record TokenPair(String accessToken, String refreshToken, Instant accessExpiresAt, Instant refreshExpiresAt) {}
