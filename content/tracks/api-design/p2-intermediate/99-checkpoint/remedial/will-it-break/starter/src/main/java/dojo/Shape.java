package dojo;

import java.util.Map;

/** The fields of the messages of one operation. */
public record Shape(Map<String, Field> request, Map<String, Field> response) {}
