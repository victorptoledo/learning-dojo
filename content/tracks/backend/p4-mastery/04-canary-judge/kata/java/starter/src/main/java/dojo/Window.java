package dojo;

/** What one side of the comparison saw during the observation window. */
public record Window(long requests, long errors, long[] latenciesMs) {
}
