package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.function.Function;

public final class ResilientClient {
    private final Discovery discovery;
    private final ZoneAwareBalancer balancer;

    public ResilientClient(Discovery discovery, ZoneAwareBalancer balancer, int failureThreshold, Duration openFor, Clock clock) {
        this.discovery = discovery;
        this.balancer = balancer;
    }

    public <T> T get(String service, Function<ServiceInstance, T> call, T fallback) {
        return call.apply(balancer.choose(discovery.instances(service)).orElseThrow());
    }

    public CircuitBreaker breakerFor(String instanceId) {
        throw new UnsupportedOperationException("TODO");
    }
}
