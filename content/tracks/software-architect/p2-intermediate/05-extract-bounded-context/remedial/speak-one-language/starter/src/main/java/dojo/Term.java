package dojo;

import java.util.Set;

/** In this context, say the word instead of the others. */
public record Term(String context, String word, Set<String> insteadOf) {}
