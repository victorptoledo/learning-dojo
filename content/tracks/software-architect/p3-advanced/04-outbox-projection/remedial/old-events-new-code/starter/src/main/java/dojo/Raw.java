package dojo;

import java.util.Map;

/** An event as it was written down. */
public record Raw(String type, int version, Map<String, String> data) {}
