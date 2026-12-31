package dojo;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.IntUnaryOperator;

/** A load balancer that compares two random servers. */
public class TwoChoices {
    private static final class Server {
        final String name;
        boolean healthy = true;
        int open;

        Server(String name) {
            this.name = name;
        }
    }

    private final Map<String, Server> servers = new LinkedHashMap<>();
    private final IntUnaryOperator random;

    public TwoChoices(List<String> servers, IntUnaryOperator random) {
        servers.forEach(name -> this.servers.put(name, new Server(name)));
        this.random = random;
    }

    public synchronized Optional<String> open() {
        List<Server> healthy = servers.values().stream().filter(server -> server.healthy).toList();
        if (healthy.isEmpty()) {
            return Optional.empty();
        }
        Server chosen = healthy.size() == 1 ? healthy.getFirst() : choose(healthy);
        chosen.open++;
        return Optional.of(chosen.name);
    }

    private Server choose(List<Server> healthy) {
        int first = random.applyAsInt(healthy.size());
        int second = random.applyAsInt(healthy.size() - 1);
        if (second >= first) {
            second++; // jump over the first pick
        }
        Server a = healthy.get(first);
        Server b = healthy.get(second);
        return b.open < a.open ? b : a;
    }

    public synchronized void close(String server) {
        Server found = find(server);
        found.open = Math.max(0, found.open - 1);
    }

    public synchronized void healthy(String server, boolean healthy) {
        find(server).healthy = healthy;
    }

    public synchronized int openAt(String server) {
        return find(server).open;
    }

    private Server find(String name) {
        Server server = servers.get(name);
        if (server == null) {
            throw new IllegalArgumentException("unknown server: " + name);
        }
        return server;
    }
}
