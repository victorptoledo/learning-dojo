package dojo;

public record Response(int status, String html, String cacheControl) {}
