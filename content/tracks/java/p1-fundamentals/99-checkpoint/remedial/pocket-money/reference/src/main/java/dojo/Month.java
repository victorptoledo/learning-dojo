package dojo;

import java.util.List;

/** The entries of one month. */
public record Month(String name, List<Entry> entries) {
    public Month {
        entries = List.copyOf(entries);
    }
}
