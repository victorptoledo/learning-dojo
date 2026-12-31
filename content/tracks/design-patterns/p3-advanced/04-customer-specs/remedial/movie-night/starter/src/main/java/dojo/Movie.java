package dojo;

import java.util.Set;

public record Movie(String title, int minutes, Set<String> genres) {}
