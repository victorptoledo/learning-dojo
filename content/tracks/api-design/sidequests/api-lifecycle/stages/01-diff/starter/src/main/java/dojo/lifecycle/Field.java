package dojo.lifecycle;

/** A request parameter or a response field: its name, its type ("string", "integer", ...) and whether it is required. */
public record Field(String name, String type, boolean required) {}
