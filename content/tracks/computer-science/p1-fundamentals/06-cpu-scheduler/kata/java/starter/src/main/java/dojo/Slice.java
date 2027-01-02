package dojo;

/** A stretch of time during which one job ran, from {@code start} to {@code end}. */
public record Slice(String name, int start, int end) {}
