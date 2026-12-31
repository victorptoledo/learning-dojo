package dojo;

import java.time.LocalDate;
import java.util.SortedSet;

public record Decision(int number, String title, Status status, LocalDate date, SortedSet<Integer> replaces) {
    public enum Status {
        PROPOSED,
        ACCEPTED,
        REJECTED,
        REPLACED
    }
}
