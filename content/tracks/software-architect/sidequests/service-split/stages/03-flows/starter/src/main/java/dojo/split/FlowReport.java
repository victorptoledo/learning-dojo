package dojo.split;

import java.util.List;

/** What a flow costs under a split: its latency, its network hops, the services it needs and their joint availability. */
public record FlowReport(String flow, int latencyMs, int hops, List<String> services, double availability) {}
