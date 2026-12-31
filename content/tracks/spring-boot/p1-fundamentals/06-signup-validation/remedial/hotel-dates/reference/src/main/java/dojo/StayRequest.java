package dojo;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.LocalDate;

@OrderedDates
public record StayRequest(@NotBlank String guest, @NotNull LocalDate from, @NotNull LocalDate to) {}
