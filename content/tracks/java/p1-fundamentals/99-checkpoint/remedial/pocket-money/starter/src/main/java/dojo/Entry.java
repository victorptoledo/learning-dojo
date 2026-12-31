package dojo;

/** One change in the wallet, in cents. */
public sealed interface Entry {
    // todo: validate and strip in the compact constructors

    record Earned(String from, long cents) implements Entry {}

    record Spent(String category, long cents) implements Entry {}

    /** Into the piggy bank. */
    record Moved(long cents) implements Entry {}
}
