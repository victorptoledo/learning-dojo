package dojo;

import java.util.List;

/** One answer: some items and the Link header, or null. */
public record Page(List<String> items, String link) {}
