package dojo;

import java.time.LocalDate;

public record Shortcut(String file, int line, LocalDate until, int adr, String owner, String reason) {}
