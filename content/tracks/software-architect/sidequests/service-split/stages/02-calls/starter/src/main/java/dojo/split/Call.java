package dojo.split;

/** One module calling another, and how many times per user request on average. */
public record Call(String from, String to, int perRequest) {}
