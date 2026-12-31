package dojo;

import java.time.LocalDate;

// todo: the constraints of the three fields, and the one of the whole record
public record StayRequest(String guest, LocalDate from, LocalDate to) {}
