package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.kernel.Kernel;
import dojo.kernel.KernelContext;
import dojo.kernel.Plugin;
import dojo.mvvm.Observable;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class PluginsAndBindingsTest {
    @Test
    void a_plugin_starts_after_the_one_it_requires() {
        List<String> order = new ArrayList<>();
        Kernel kernel = new Kernel();
        kernel.register(simple("app", List.of("db"), order));
        kernel.register(simple("db", List.of(), order));
        kernel.start();
        assertEquals(List.of("db", "app"), order);
    }

    @Test
    void a_subscriber_sees_the_current_value_and_changes() {
        Observable<Integer> count = new Observable<>(1);
        List<Integer> seen = new ArrayList<>();
        count.subscribe(seen::add);
        count.set(2);
        assertEquals(List.of(1, 2), seen);
    }

    private static Plugin simple(String id, List<String> requires, List<String> order) {
        return new Plugin() {
            public String id() { return id; }
            public List<String> requires() { return requires; }
            public void start(KernelContext context) { order.add(id); }
        };
    }
}
