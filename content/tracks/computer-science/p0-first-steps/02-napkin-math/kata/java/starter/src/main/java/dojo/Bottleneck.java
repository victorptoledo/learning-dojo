package dojo;

/** The most expensive operation of a plan and its share of the total, between 0 and 1. */
public record Bottleneck(Operation operation, double share) {}
