package dojo;

import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.HealthIndicator;
import org.springframework.stereotype.Component;

@Component
public class LetterHealth implements HealthIndicator {
    public LetterHealth(LetterWorker worker, Outbox outbox) {
        // todo
    }

    @Override
    public Health health() {
        throw new UnsupportedOperationException("todo health");
    }
}
