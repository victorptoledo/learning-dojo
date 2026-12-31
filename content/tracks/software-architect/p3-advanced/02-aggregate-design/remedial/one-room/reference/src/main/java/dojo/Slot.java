package dojo;

import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;

/** A time from a start until before an end. */
public record Slot(LocalDateTime start, LocalDateTime end) {
    private static final int QUARTER = 15;

    public Slot {
        if (!end.isAfter(start) || !isQuarter(start) || !isQuarter(end)) {
            throw new IllegalArgumentException("no good slot: " + start + " to " + end);
        }
    }

    private static boolean isQuarter(LocalDateTime time) {
        return time.getMinute() % QUARTER == 0 && time.equals(time.truncatedTo(ChronoUnit.MINUTES));
    }

    public boolean overlaps(Slot other) {
        return start.isBefore(other.end) && other.start.isBefore(end);
    }
}
