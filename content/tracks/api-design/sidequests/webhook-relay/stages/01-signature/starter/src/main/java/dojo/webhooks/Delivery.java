package dojo.webhooks;

/** A webhook as the receiver sees it: the event id, the resource it is about, that resource's version, and the body. */
public record Delivery(String eventId, String resource, long version, String body) {}
