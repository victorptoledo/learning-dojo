package dojo;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;

/** Reads and measures flights. */
public final class Flights {
    private Flights() {}

    /** The real duration in minutes. */
    public static long minutes(Flight flight) {
        throw new UnsupportedOperationException("todo minutes of " + flight);
    }

    /** The calendar days from the departure date to the arrival date. */
    public static long daysLater(Flight flight) {
        throw new UnsupportedOperationException("todo daysLater of " + flight);
    }

    /** The flights in the file, in order. */
    public static List<Flight> read(Path file) throws IOException {
        throw new UnsupportedOperationException("todo read " + file);
    }
}
