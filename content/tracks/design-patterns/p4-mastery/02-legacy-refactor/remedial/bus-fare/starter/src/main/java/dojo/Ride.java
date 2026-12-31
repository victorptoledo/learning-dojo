package dojo;

/** One ride. */
public record Ride(Passenger passenger, int zones, boolean night, boolean card) {
    // todo: at least one zone
}
