package dojo;

import java.util.List;

/** The entries of one month. todo: keep an unmodifiable copy of the list. */
public record Month(String name, List<Entry> entries) {}
