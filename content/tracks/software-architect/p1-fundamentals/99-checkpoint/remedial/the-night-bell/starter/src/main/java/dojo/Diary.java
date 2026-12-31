package dojo;

import java.time.LocalDateTime;

/** Remembers who came. */
public interface Diary {
    void write(LocalDateTime when, String text);

    /** How many visits there were at this time or later. */
    long visitsSince(LocalDateTime time);
}
