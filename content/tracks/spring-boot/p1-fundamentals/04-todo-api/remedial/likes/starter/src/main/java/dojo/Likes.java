package dojo;

import java.util.List;

/** The answer of GET /pages/{page}/likes. */
public record Likes(String page, int count, List<String> users) {}
