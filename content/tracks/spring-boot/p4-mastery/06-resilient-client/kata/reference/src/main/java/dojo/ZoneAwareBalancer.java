package dojo;

import java.util.List;
import java.util.Optional;
import java.util.function.Predicate;

/** Round robin over the healthy instances, preferring the caller's own zone. */
public final class ZoneAwareBalancer {
    private final String zone;
    private int next;

    public ZoneAwareBalancer(String zone) {
        this.zone = zone;
    }

    public synchronized Optional<ServiceInstance> choose(List<ServiceInstance> instances) {
        return choose(instances, instance -> true);
    }

    /** The same, among the instances the filter accepts. */
    public synchronized Optional<ServiceInstance> choose(List<ServiceInstance> instances, Predicate<ServiceInstance> filter) {
        List<ServiceInstance> healthy = instances.stream().filter(ServiceInstance::healthy).filter(filter).toList();
        List<ServiceInstance> local = healthy.stream().filter(i -> i.zone().equals(zone)).toList();
        List<ServiceInstance> candidates = local.isEmpty() ? healthy : local;
        if (candidates.isEmpty()) {
            return Optional.empty();
        }
        ServiceInstance chosen = candidates.get(Math.floorMod(next, candidates.size()));
        next++;
        return Optional.of(chosen);
    }
}
