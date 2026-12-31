package dojo;

import java.time.LocalDate;

public record Person(String name, String email, LocalDate born) {}
