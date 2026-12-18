package dojo.smells;

import java.util.List;

/** A commit of the history: its id and the classes it changed. */
public record Commit(String id, List<String> classes) {

    public Commit {
        classes = List.copyOf(classes);
    }
}
