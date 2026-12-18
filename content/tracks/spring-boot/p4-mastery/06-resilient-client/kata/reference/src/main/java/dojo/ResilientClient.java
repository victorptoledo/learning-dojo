package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;

/**
 * Finds the instances of a service, picks one, protects each instance with its own breaker,
 * tries one other instance when a call fails, and falls back when nothing works.
 */
public final class ResilientClient {
    private static final Object FAILED = new Object();

    private final Discovery discovery;
    private final ZoneAwareBalancer balancer;
    private final int failureThreshold;
    private final Duration openFor;
    private final Clock clock;
    private final Map<String, CircuitBreaker> breakers = new ConcurrentHashMap<>();

    public ResilientClient(Discovery discovery, ZoneAwareBalancer balancer, int failureThreshold, Duration openFor, Clock clock) {
        this.discovery = discovery;
        this.balancer = balancer;
        this.failureThreshold = failureThreshold;
        this.openFor = openFor;
        this.clock = clock;
    }

    public <T> T get(String service, Function<ServiceInstance, T> call, T fallback) {
        List<ServiceInstance> instances = discovery.instances(service);
        Set<String> tried = new HashSet<>();
        for (int attempt = 0; attempt < 2; attempt++) {
            Optional<ServiceInstance> chosen = balancer.choose(instances,
                    i -> !tried.contains(i.id()) && breakerFor(i.id()).permits());
            if (chosen.isEmpty()) {
                break;
            }
            ServiceInstance instance = chosen.get();
            tried.add(instance.id());
            Object result = breakerFor(instance.id()).call(() -> call.apply(instance), e -> FAILED);
            if (result != FAILED) {
                @SuppressWarnings("unchecked")
                T value = (T) result;
                return value;
            }
        }
        return fallback;
    }

    public CircuitBreaker breakerFor(String instanceId) {
        return breakers.computeIfAbsent(instanceId, id -> new CircuitBreaker(id, failureThreshold, openFor, clock));
    }
}
