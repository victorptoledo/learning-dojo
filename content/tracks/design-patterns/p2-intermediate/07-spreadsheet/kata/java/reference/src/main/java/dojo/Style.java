package dojo;

/** Intrinsic, immutable state shared by every cell that looks the same (Flyweight). */
public record Style(boolean bold, String color) {}
