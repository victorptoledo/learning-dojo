package dojo.webhooks;

/** A subscriber's URL and the secret its deliveries are signed with. */
public record Endpoint(String url, String secret) {}
