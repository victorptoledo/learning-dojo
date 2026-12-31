package dojo;

/** Builds the text printed on a theatre ticket. */
public final class TicketLabel {
    private TicketLabel() {}

    /** The seat, for example "seat 007". */
    public static String seat(int number) {
        throw new UnsupportedOperationException("todo seat " + number);
    }

    /** The whole label, for example "HAMLET - seat 007". */
    public static String label(String show, int number) {
        throw new UnsupportedOperationException("todo label " + show + " " + number);
    }
}
