package dojo.quotes.web;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;

public record QuoteRequest(@Positive int weightGrams, @NotBlank String zone) {
}
