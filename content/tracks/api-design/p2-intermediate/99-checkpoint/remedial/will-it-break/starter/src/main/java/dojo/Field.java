package dojo;

import java.util.Set;

/** values is empty when everything is allowed. */
public record Field(String type, boolean required, Set<String> values) {}
