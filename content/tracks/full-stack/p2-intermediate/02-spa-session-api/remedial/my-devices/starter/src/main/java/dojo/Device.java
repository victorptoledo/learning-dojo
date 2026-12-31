package dojo;

import java.time.Instant;

public record Device(String name, Instant lastUsed, boolean current) {}
