package dojo;

/** The order as the new checkout context models it. */
public record Order(String id, String customer, OrderStatus status, long totalCents) {
}
