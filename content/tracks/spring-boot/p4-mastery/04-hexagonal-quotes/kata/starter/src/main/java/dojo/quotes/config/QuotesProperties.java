package dojo.quotes.config;

import java.util.Map;
import java.util.Set;
import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties("quotes")
public record QuotesProperties(Map<String, Rate> carriers) {
    public record Rate(long baseCents, long perKgCents, int maxGrams, Set<String> zones) {
    }
}
