package dojo;

import java.util.List;

/** The registry: which instances a service has right now. */
public interface Discovery {
    List<ServiceInstance> instances(String service);
}
