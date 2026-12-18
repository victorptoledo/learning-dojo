package dojo.quotes.config;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.PositiveOrZero;
import java.util.Map;
import java.util.Set;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

/** Checked at startup: a wrong rate stops the application before it quotes anything. */
@ConfigurationProperties("quotes")
@Validated
public record QuotesProperties(@NotEmpty Map<String, @Valid Rate> carriers) {
    public record Rate(
            @PositiveOrZero long baseCents,
            @Positive long perKgCents,
            @Positive int maxGrams,
            @NotEmpty Set<String> zones) {
    }
}
