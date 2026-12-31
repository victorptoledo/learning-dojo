package dojo;

import java.util.Map;

/** from and to are both sent. */
public record Answer(int status, long from, long to, Map<String, String> headers) {}
