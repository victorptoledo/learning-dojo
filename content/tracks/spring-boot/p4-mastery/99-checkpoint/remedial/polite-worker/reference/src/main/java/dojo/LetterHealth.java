package dojo;

import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.HealthIndicator;
import org.springframework.stereotype.Component;

@Component
public class LetterHealth implements HealthIndicator {
    private final LetterWorker worker;
    private final Outbox outbox;

    public LetterHealth(LetterWorker worker, Outbox outbox) {
        this.worker = worker;
        this.outbox = outbox;
    }

    @Override
    public Health health() {
        String error = worker.isRunning() ? worker.lastError() : "stopped";
        Health.Builder health = error == null ? Health.up() : Health.down().withDetail("error", error);
        return health.withDetail("waiting", outbox.size()).build();
    }
}
