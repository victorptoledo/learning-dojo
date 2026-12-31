package dojo;

/** One ride. */
public record Ride(Passenger passenger, int zones, boolean night, boolean card) {
    public Ride {
        if (zones < 1) {
            throw new IllegalArgumentException("zones " + zones);
        }
    }
}
