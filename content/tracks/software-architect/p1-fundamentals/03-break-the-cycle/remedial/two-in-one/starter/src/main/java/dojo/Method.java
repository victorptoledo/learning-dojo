package dojo;

import java.util.Set;

/** A method, the fields that it uses and the methods of the same class that it calls. */
public record Method(String name, Set<String> fields, Set<String> calls) {}
