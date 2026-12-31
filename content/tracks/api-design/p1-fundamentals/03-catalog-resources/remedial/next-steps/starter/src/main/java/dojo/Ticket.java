package dojo;

public record Ticket(String id, String owner, State state) {
    public enum State {
        RESERVED,
        PAID,
        CANCELED,
        REFUNDED
    }
}
