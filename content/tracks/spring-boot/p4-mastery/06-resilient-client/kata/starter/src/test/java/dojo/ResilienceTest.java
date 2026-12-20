package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import org.junit.jupiter.api.Test;

class ResilienceTest {
    @Test
    void three_failures_open_the_breaker() {
        CircuitBreaker breaker = new CircuitBreaker("pricing", 3, Duration.ofSeconds(30),
                Clock.fixed(Instant.parse("2026-12-18T10:00:00Z"), ZoneOffset.UTC));
        for (int i = 0; i < 3; i++) {
            breaker.call(() -> { throw new IllegalStateException("down"); }, e -> "fallback");
        }
        assertEquals(BreakerState.OPEN, breaker.state());
    }

    @Test
    void unhealthy_instances_are_never_chosen() {
        ZoneAwareBalancer balancer = new ZoneAwareBalancer("eu-1a");
        List<ServiceInstance> instances = List.of(new ServiceInstance("a1", "eu-1a", false), new ServiceInstance("a2", "eu-1a", true));
        assertEquals("a2", balancer.choose(instances).orElseThrow().id());
    }
}
