package dojo;

/** Who is on the bus, and what this kind of person pays. */
public enum Passenger {
    ADULT,
    CHILD,
    STUDENT,
    SENIOR;

    /** The price for this kind of person. */
    public long discount(long cents) {
        throw new UnsupportedOperationException("todo discount");
    }
}
