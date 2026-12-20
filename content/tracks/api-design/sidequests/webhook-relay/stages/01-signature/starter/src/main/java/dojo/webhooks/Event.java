package dojo.webhooks;

/** Something that happened, to be delivered to subscribers. The body is JSON. */
public record Event(String id, String type, String body) {}
