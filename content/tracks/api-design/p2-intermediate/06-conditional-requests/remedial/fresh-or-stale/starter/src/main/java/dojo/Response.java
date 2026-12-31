package dojo;

import java.util.Map;

/** Header names are in small letters. */
public record Response(int status, Map<String, String> headers, String body) {}
