package dojo.kernel;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** The core of a microkernel architecture: registers plugins and starts them. See README.md. */
public final class Kernel {
    private final List<Plugin> plugins = new ArrayList<>();

    public void register(Plugin plugin) {
        plugins.add(plugin);
    }

    public Map<String, PluginState> start() {
        Map<String, PluginState> states = new LinkedHashMap<>();
        for (Plugin plugin : plugins) {
            plugin.start(null);
            states.put(plugin.id(), PluginState.STARTED);
        }
        return states;
    }

    public <T> Optional<T> service(Class<T> type) {
        return Optional.empty();
    }
}
