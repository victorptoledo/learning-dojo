package dojo;

/** One running instance of a service, as the discovery registry reports it. */
public record ServiceInstance(String id, String zone, boolean healthy) {
}
