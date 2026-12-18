package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ClientGradingTest {
    static final ServiceInstance A1 = new ServiceInstance("a1", "eu-1a", true);
    static final ServiceInstance A2 = new ServiceInstance("a2", "eu-1a", true);
    static final ServiceInstance B1 = new ServiceInstance("b1", "eu-1b", true);

    final MutableClock clock = new MutableClock(Instant.parse("2026-12-18T10:00:00Z"));
    final List<String> calls = new ArrayList<>();

    String callFailingOn(ServiceInstance instance, Set<String> broken) {
        calls.add(instance.id());
        if (broken.contains(instance.id())) {
            throw new IllegalStateException(instance.id() + " is down");
        }
        return "price from " + instance.id();
    }

    @Test
    void the_balancer_prefers_its_zone_and_rotates() {
        ZoneAwareBalancer balancer = new ZoneAwareBalancer("eu-1a");
        List<ServiceInstance> all = List.of(B1, A1, A2);
        assertEquals(Optional.of(A1), balancer.choose(all));
        assertEquals(Optional.of(A2), balancer.choose(all));
        assertEquals(Optional.of(A1), balancer.choose(all));
    }

    @Test
    void the_balancer_skips_unhealthy_instances_and_leaves_its_zone_only_when_it_must() {
        ZoneAwareBalancer balancer = new ZoneAwareBalancer("eu-1a");
        ServiceInstance sick = new ServiceInstance("a1", "eu-1a", false);
        assertEquals(Optional.of(A2), balancer.choose(List.of(sick, A2, B1)));
        assertEquals(Optional.of(A2), balancer.choose(List.of(sick, A2, B1)));
        assertEquals(Optional.of(B1), balancer.choose(List.of(sick, B1)));
        assertEquals(Optional.empty(), balancer.choose(List.of(sick)));
        assertEquals(Optional.empty(), balancer.choose(List.of()));
    }

    @Test
    void a_failed_call_is_tried_once_on_another_instance() {
        ResilientClient client = new ResilientClient(s -> List.of(A1, A2, B1), new ZoneAwareBalancer("eu-1a"), 3, Duration.ofSeconds(30), clock);
        assertEquals("price from a2", client.get("pricing", i -> callFailingOn(i, Set.of("a1")), "no price"));
        assertEquals(List.of("a1", "a2"), calls);
    }

    @Test
    void when_every_instance_fails_the_fallback_answers_after_two_attempts() {
        ResilientClient client = new ResilientClient(s -> List.of(A1, A2, B1), new ZoneAwareBalancer("eu-1a"), 3, Duration.ofSeconds(30), clock);
        assertEquals("no price", client.get("pricing", i -> callFailingOn(i, Set.of("a1", "a2", "b1")), "no price"));
        assertEquals(2, calls.size());
        assertEquals("no price", new ResilientClient(s -> List.of(), new ZoneAwareBalancer("eu-1a"), 3, Duration.ofSeconds(30), clock)
                .get("pricing", i -> callFailingOn(i, Set.of()), "no price"));
        assertEquals(2, calls.size(), "with no instance nothing is called");
    }

    @Test
    void an_instance_whose_breaker_opened_is_skipped_until_its_trial() {
        ResilientClient client = new ResilientClient(s -> List.of(A1, A2), new ZoneAwareBalancer("eu-1a"), 2, Duration.ofSeconds(30), clock);
        for (int i = 0; i < 6; i++) {
            assertEquals("price from a2", client.get("pricing", inst -> callFailingOn(inst, Set.of("a1")), "no price"));
        }
        assertEquals(BreakerState.OPEN, client.breakerFor("a1").state());
        long callsToA1 = calls.stream().filter("a1"::equals).count();
        assertEquals(2, callsToA1, "a1 is no longer called once its breaker is open");
        clock.advance(Duration.ofSeconds(30));
        calls.clear();
        for (int i = 0; i < 2; i++) {
            client.get("pricing", inst -> callFailingOn(inst, Set.of()), "no price");
        }
        assertTrue(calls.contains("a1"), "after the wait a1 gets a trial call");
        assertEquals(BreakerState.CLOSED, client.breakerFor("a1").state());
    }

    @Test
    void each_instance_has_its_own_breaker() {
        ResilientClient client = new ResilientClient(s -> List.of(A1, A2), new ZoneAwareBalancer("eu-1a"), 1, Duration.ofSeconds(30), clock);
        client.get("pricing", inst -> callFailingOn(inst, Set.of("a1")), "no price");
        assertEquals(BreakerState.OPEN, client.breakerFor("a1").state());
        assertEquals(BreakerState.CLOSED, client.breakerFor("a2").state());
        assertTrue(client.breakerFor("a1") == client.breakerFor("a1"));
    }
}
