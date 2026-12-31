package dojo;

/** How a job ended, and how many attempts it took. */
public sealed interface Outcome<T> {
    record Done<T>(T value, int attempts) implements Outcome<T> {}

    record GaveUp<T>(String message, int attempts) implements Outcome<T> {}
}
