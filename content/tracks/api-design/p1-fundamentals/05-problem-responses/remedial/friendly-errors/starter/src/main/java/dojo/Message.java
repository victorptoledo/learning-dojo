package dojo;

import java.util.SortedMap;

/** What a person sees. */
public record Message(String text, SortedMap<String, String> fields) {}
