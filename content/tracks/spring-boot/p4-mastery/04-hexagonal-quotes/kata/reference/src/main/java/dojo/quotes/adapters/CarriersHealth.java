package dojo.quotes.adapters;

import dojo.quotes.domain.QuoteService;
import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.HealthIndicator;
import org.springframework.stereotype.Component;

/** Part of readiness: the instance can answer only if it knows at least one carrier. */
@Component("carriers")
public class CarriersHealth implements HealthIndicator {
    private final QuoteService quotes;

    public CarriersHealth(QuoteService quotes) {
        this.quotes = quotes;
    }

    @Override
    public Health health() {
        int count = quotes.carrierCount();
        return (count > 0 ? Health.up() : Health.down()).withDetail("count", count).build();
    }
}
