package dojo;

/** A job: when it arrives and how much CPU time it needs. */
public record Job(String name, int arrival, int burst) {}
