package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.kernel.Kernel;
import dojo.kernel.KernelContext;
import dojo.kernel.Plugin;
import dojo.kernel.PluginState;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

class KernelGradingTest {
    interface Clock { long now(); }
    interface Greeter { String greet(String name); }

    final List<String> started = new ArrayList<>();

    Plugin plugin(String id, List<String> requires, Consumer<KernelContext> body) {
        return new Plugin() {
            public String id() { return id; }
            public List<String> requires() { return requires; }
            public void start(KernelContext context) {
                started.add(id);
                body.accept(context);
            }
        };
    }

    Plugin plugin(String id, String... requires) {
        return plugin(id, List.of(requires), c -> { });
    }

    @Test
    void plugins_start_after_what_they_require_and_otherwise_in_registration_order() {
        Kernel kernel = new Kernel();
        kernel.register(plugin("reports", "storage", "auth"));
        kernel.register(plugin("auth", "storage"));
        kernel.register(plugin("ui"));
        kernel.register(plugin("storage"));
        Map<String, PluginState> states = kernel.start();
        assertEquals(List.of("ui", "storage", "auth", "reports"), started);
        assertEquals(List.of("ui", "storage", "auth", "reports"), List.copyOf(states.keySet()));
        assertTrue(states.values().stream().allMatch(s -> s == PluginState.STARTED));
    }

    @Test
    void plugins_share_services_through_the_kernel_only() {
        Kernel kernel = new Kernel();
        kernel.register(plugin("greeter", List.of("clock"), c -> {
            Clock clock = c.lookup(Clock.class).orElseThrow();
            c.provide(Greeter.class, name -> "hello " + name + " at " + clock.now());
        }));
        kernel.register(plugin("clock", List.of(), c -> c.provide(Clock.class, () -> 42L)));
        kernel.start();
        assertEquals("hello ana at 42", kernel.service(Greeter.class).orElseThrow().greet("ana"));
        assertTrue(kernel.service(String.class).isEmpty());
    }

    @Test
    void a_failing_plugin_is_isolated_and_its_dependents_are_skipped() {
        Kernel kernel = new Kernel();
        kernel.register(plugin("broken", List.of(), c -> {
            c.provide(Clock.class, () -> 1L);
            throw new IllegalStateException("boom");
        }));
        kernel.register(plugin("needs-broken", "broken"));
        kernel.register(plugin("indirect", "needs-broken"));
        kernel.register(plugin("fine"));
        Map<String, PluginState> states = kernel.start();
        assertEquals(PluginState.FAILED, states.get("broken"));
        assertEquals(PluginState.SKIPPED, states.get("needs-broken"));
        assertEquals(PluginState.SKIPPED, states.get("indirect"));
        assertEquals(PluginState.STARTED, states.get("fine"));
        assertEquals(List.of("broken", "fine"), started);
        assertTrue(kernel.service(Clock.class).isEmpty(), "services of a failed plugin are discarded");
    }

    @Test
    void a_missing_requirement_skips_the_plugin() {
        Kernel kernel = new Kernel();
        kernel.register(plugin("export", "pdf"));
        kernel.register(plugin("core"));
        Map<String, PluginState> states = kernel.start();
        assertEquals(PluginState.SKIPPED, states.get("export"));
        assertEquals(PluginState.STARTED, states.get("core"));
        assertEquals(List.of("core"), started);
    }

    @Test
    void duplicates_cycles_and_double_provides_are_refused() {
        Kernel kernel = new Kernel();
        kernel.register(plugin("a"));
        assertThrows(IllegalArgumentException.class, () -> kernel.register(plugin("a")));

        Kernel cyclic = new Kernel();
        cyclic.register(plugin("free"));
        cyclic.register(plugin("x", "y"));
        cyclic.register(plugin("y", "x"));
        assertThrows(IllegalStateException.class, cyclic::start);
        assertEquals(List.of(), started);

        Kernel twice = new Kernel();
        twice.register(plugin("c1", List.of(), c -> c.provide(Clock.class, () -> 1L)));
        twice.register(plugin("c2", List.of(), c -> c.provide(Clock.class, () -> 2L)));
        Map<String, PluginState> states = twice.start();
        assertEquals(PluginState.FAILED, states.get("c2"));
        assertEquals(1L, twice.service(Clock.class).orElseThrow().now());
    }
}
