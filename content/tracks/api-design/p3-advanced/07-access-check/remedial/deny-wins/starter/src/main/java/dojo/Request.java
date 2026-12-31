package dojo;

import java.util.Map;

public record Request(String user, String action, String resource, Map<String, String> facts) {}
