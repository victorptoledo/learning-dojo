package dojo;

import java.util.Set;

/** The server that knows the truth and is far away. */
@FunctionalInterface
public interface Origin {
    /** maxAge is in seconds. */
    record Answer(String body, int maxAge, Set<String> tags) {}

    Answer fetch(String path);
}
