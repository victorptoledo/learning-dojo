package dojo.webhooks;

/** One delivery attempt: when, which try (from 1) and its outcome. */
public record Attempt(String url, String eventId, long at, int attempt, String outcome) {}
