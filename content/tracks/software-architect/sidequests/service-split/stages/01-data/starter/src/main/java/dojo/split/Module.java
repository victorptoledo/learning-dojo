package dojo.split;

import java.util.Set;

/** A module of the monolith and the tables it writes and reads. */
public record Module(String name, Set<String> writes, Set<String> reads) {

    public Module {
        writes = Set.copyOf(writes);
        reads = Set.copyOf(reads);
    }
}
