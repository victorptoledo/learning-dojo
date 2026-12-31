package dojo;

import java.util.List;
import java.util.Map;

/** One field of a query. */
public record Field(String alias, String name, Map<String, Object> arguments, List<Field> fields) {}
