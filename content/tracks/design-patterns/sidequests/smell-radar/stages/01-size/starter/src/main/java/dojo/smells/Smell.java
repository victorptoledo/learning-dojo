package dojo.smells;

/** A smell: its kind, where it is ("Order" or "Order.total") and a short detail with the numbers. */
public record Smell(String kind, String where, String detail) {}
