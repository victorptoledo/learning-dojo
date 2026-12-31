package dojo;

import java.util.Map;

public record Answer(int status, Map<String, String> headers) {}
