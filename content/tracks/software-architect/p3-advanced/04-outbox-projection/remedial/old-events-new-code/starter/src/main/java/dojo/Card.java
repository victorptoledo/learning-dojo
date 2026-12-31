package dojo;

import java.util.SortedSet;

public record Card(String name, SortedSet<String> borrowed, long feeCents, int version) {}
