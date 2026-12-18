package dojo.library;

import java.time.LocalDate;

/** A copy of a book lent to a member until a due date. */
public record Loan(String id, String isbn, String member, LocalDate due, boolean returned) {}
