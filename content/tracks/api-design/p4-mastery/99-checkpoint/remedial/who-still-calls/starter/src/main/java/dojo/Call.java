package dojo;

import java.time.Instant;

public record Call(String client, String path, int status, Instant at) {}
