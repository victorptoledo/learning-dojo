package dojo;

public record Message(int partition, long offset, String key, String body) {}
