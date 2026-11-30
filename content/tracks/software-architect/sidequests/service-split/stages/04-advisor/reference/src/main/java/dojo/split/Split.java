package dojo.split;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** Measures a candidate split of a monolith's modules into services. See README.md. */
public final class Split {

    public static final int NETWORK_MS = 5;

    private final List<Module> modules;
    private final Map<String, String> serviceOf;

    public Split(List<Module> modules, Map<String, String> serviceOf) {
        Set<String> names = new TreeSet<>();
        for (Module module : modules) {
            if (!names.add(module.name())) {
                throw new IllegalArgumentException("duplicate module " + module.name());
            }
            if (!serviceOf.containsKey(module.name())) {
                throw new IllegalArgumentException("module " + module.name() + " has no service");
            }
        }
        for (String name : serviceOf.keySet()) {
            if (!names.contains(name)) {
                throw new IllegalArgumentException("unknown module " + name);
            }
        }
        this.modules = List.copyOf(modules);
        this.serviceOf = Map.copyOf(serviceOf);
    }

    public String service(String module) {
        String service = serviceOf.get(module);
        if (service == null) {
            throw new IllegalArgumentException("unknown module " + module);
        }
        return service;
    }

    public Set<String> services() {
        return new TreeSet<>(serviceOf.values());
    }

    // --- stage 1: data ---------------------------------------------------------------------------

    public List<String> dataFindings() {
        Map<String, Set<String>> writers = new TreeMap<>();
        for (Module module : modules) {
            for (String table : module.writes()) {
                writers.computeIfAbsent(table, t -> new TreeSet<>()).add(service(module.name()));
            }
        }
        List<String> findings = new ArrayList<>();
        writers.forEach((table, services) -> {
            if (services.size() > 1) {
                findings.add("shared write: " + table + " written by " + String.join(", ", services));
            }
        });
        Set<String> reads = new TreeSet<>();
        for (Module module : modules) {
            String reader = service(module.name());
            for (String table : module.reads()) {
                Set<String> owners = writers.get(table);
                if (owners == null) {
                    reads.add("orphan table: " + table);
                } else if (owners.size() == 1 && !owners.contains(reader)) {
                    reads.add("cross read: " + reader + " reads " + table + " owned by " + owners.iterator().next());
                }
            }
        }
        findings.addAll(reads);
        return List.copyOf(findings);
    }

    // --- stage 2: calls --------------------------------------------------------------------------

    public CallReport calls(List<Call> calls, int chattyAt) {
        Map<String, Integer> edges = new TreeMap<>();
        int remote = 0;
        for (Call call : calls) {
            String from = service(call.from());
            String to = service(call.to());
            if (!from.equals(to)) {
                remote += call.perRequest();
                edges.merge(from + " -> " + to, call.perRequest(), Integer::sum);
            }
        }
        List<String> remoteEdges = new ArrayList<>();
        List<String> chatty = new ArrayList<>();
        edges.forEach((edge, count) -> {
            remoteEdges.add(edge + " x" + count);
            if (count >= chattyAt) {
                chatty.add(edge);
            }
        });
        return new CallReport(remote, List.copyOf(remoteEdges), List.copyOf(chatty));
    }

    // --- stage 3: flows --------------------------------------------------------------------------

    public FlowReport flow(Flow flow, Map<String, Double> availability) {
        int latency = 0;
        int hops = 0;
        Set<String> touched = new TreeSet<>();
        String current = service(flow.entry());
        touched.add(current);
        for (Flow.Step step : flow.steps()) {
            String from = service(step.from());
            String to = service(step.to());
            latency += step.workMs();
            if (!from.equals(to)) {
                hops++;
                latency += 2 * NETWORK_MS;
            }
            touched.add(from);
            touched.add(to);
        }
        double up = 1.0;
        for (String service : touched) {
            Double value = availability.get(service);
            if (value == null) {
                throw new IllegalArgumentException("no availability for " + service);
            }
            up *= value;
        }
        return new FlowReport(flow.name(), latency, hops, List.copyOf(touched), Math.round(up * 1_000_000) / 1_000_000.0);
    }

    // --- stage 4: advice -------------------------------------------------------------------------

    public static List<Ranking> rank(Map<String, Map<String, String>> candidates, List<Module> modules, List<Call> calls,
            List<Flow> flows, Map<String, Double> availability, int sloMs) {
        List<Ranking> rankings = new ArrayList<>();
        candidates.forEach((name, serviceOf) -> {
            Split split = new Split(modules, serviceOf);
            List<String> reasons = new ArrayList<>();
            split.dataFindings().stream().filter(f -> f.startsWith("shared write: ")).forEach(reasons::add);
            int worst = 0;
            for (Flow flow : flows) {
                FlowReport report = split.flow(flow, availability);
                worst = Math.max(worst, report.latencyMs());
                if (report.latencyMs() > sloMs) {
                    reasons.add("flow " + flow.name() + " takes " + report.latencyMs() + " ms, over " + sloMs);
                }
            }
            rankings.add(new Ranking(name, reasons.isEmpty(), List.copyOf(reasons),
                    split.calls(calls, Integer.MAX_VALUE).remoteCallsPerRequest(), worst));
        });
        rankings.sort(Comparator.comparing((Ranking r) -> !r.accepted())
                .thenComparingInt(Ranking::remoteCalls)
                .thenComparingInt(Ranking::worstLatencyMs)
                .thenComparing(Ranking::name));
        return List.copyOf(rankings);
    }
}
