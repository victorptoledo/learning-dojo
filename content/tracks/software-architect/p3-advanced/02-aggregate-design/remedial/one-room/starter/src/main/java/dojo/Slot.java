package dojo;

import java.time.LocalDateTime;

/** A time from a start until before an end. */
public record Slot(LocalDateTime start, LocalDateTime end) {
    // todo: refuse wrong times

    public boolean overlaps(Slot other) {
        throw new UnsupportedOperationException("todo overlaps");
    }
}
