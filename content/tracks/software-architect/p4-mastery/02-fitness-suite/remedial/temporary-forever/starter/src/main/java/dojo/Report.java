package dojo;

import java.util.List;

public record Report(List<String> errors, List<String> warnings) {}
