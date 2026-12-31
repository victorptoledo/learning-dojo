package dojo;

/** Builds the text printed on a theatre ticket. */
public final class TicketLabel {
    private TicketLabel() {}

    /** The seat, for example "seat 007". */
    public static String seat(int number) {
        return "seat %03d".formatted(number);
    }

    /** The whole label, for example "HAMLET - seat 007". */
    public static String label(String show, int number) {
        String name = show == null || show.isBlank() ? "Free show" : show.strip();
        return name.toUpperCase() + " - " + seat(number);
    }
}
