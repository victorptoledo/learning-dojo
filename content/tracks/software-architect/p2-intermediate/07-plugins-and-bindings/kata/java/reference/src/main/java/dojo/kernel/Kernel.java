package dojo.kernel;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/** The core of a microkernel architecture: registers plugins and starts them. See README.md. */
public final class Kernel {
    private final Map<String, Plugin> plugins = new LinkedHashMap<>();
    private final Map<Class<?>, Object> services = new HashMap<>();
    private boolean started;

    public void register(Plugin plugin) {
        if (started) {
            throw new IllegalStateException("the kernel has already started");
        }
        if (plugins.putIfAbsent(plugin.id(), plugin) != null) {
            throw new IllegalArgumentException("duplicate plugin id " + plugin.id());
        }
    }

    public Map<String, PluginState> start() {
        if (started) {
            throw new IllegalStateException("the kernel has already started");
        }
        started = true;
        // Work out the whole order first, so a cycle is reported before anything starts.
        List<Plugin> order = new ArrayList<>();
        Set<String> handled = new HashSet<>();
        List<Plugin> waiting = new ArrayList<>(plugins.values());
        while (!waiting.isEmpty()) {
            Plugin next = null;
            for (Plugin candidate : waiting) {
                if (candidate.requires().stream().allMatch(handled::contains)
                        || candidate.requires().stream().anyMatch(id -> !plugins.containsKey(id))) {
                    next = candidate;
                    break;
                }
            }
            if (next == null) {
                List<String> cycle = waiting.stream().map(Plugin::id).toList();
                throw new IllegalStateException("dependency cycle among " + cycle);
            }
            waiting.remove(next);
            handled.add(next.id());
            order.add(next);
        }
        Map<String, PluginState> states = new LinkedHashMap<>();
        for (Plugin plugin : order) {
            states.put(plugin.id(), run(plugin, states));
        }
        return states;
    }

    private PluginState run(Plugin plugin, Map<String, PluginState> states) {
        for (String required : plugin.requires()) {
            if (states.get(required) != PluginState.STARTED) {
                return PluginState.SKIPPED;
            }
        }
        Map<Class<?>, Object> provided = new HashMap<>();
        KernelContext context = new KernelContext() {
            @Override
            public <T> void provide(Class<T> type, T service) {
                if (services.containsKey(type) || provided.containsKey(type)) {
                    throw new IllegalStateException(type.getSimpleName() + " is already provided");
                }
                provided.put(type, service);
            }

            @Override
            public <T> Optional<T> lookup(Class<T> type) {
                Object own = provided.get(type);
                return Optional.ofNullable(type.cast(own != null ? own : services.get(type)));
            }
        };
        try {
            plugin.start(context);
        } catch (RuntimeException e) {
            return PluginState.FAILED;
        }
        services.putAll(provided);
        return PluginState.STARTED;
    }

    public <T> Optional<T> service(Class<T> type) {
        return Optional.ofNullable(type.cast(services.get(type)));
    }
}
