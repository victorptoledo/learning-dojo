package dojo;

/** A candidate asks for a vote. */
public record Request(int term, String candidate, long lastTerm, long lastIndex) {}
