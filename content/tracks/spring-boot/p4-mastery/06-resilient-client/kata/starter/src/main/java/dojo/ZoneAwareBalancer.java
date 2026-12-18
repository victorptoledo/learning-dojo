package dojo;

import java.util.List;
import java.util.Optional;

public final class ZoneAwareBalancer {
    private final String zone;

    public ZoneAwareBalancer(String zone) {
        this.zone = zone;
    }

    public Optional<ServiceInstance> choose(List<ServiceInstance> instances) {
        return instances.stream().findFirst();
    }
}
