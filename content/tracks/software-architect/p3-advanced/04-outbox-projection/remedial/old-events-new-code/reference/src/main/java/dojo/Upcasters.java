package dojo;

import java.util.HashMap;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Function;

/** Translates old events to the newest version. */
public class Upcasters {
    private final Map<String, TreeMap<Integer, Function<Map<String, String>, Map<String, String>>>> steps = new HashMap<>();

    public Upcasters add(String type, int from, Function<Map<String, String>, Map<String, String>> change) {
        if (steps.computeIfAbsent(type, t -> new TreeMap<>()).putIfAbsent(from, change) != null) {
            throw new IllegalArgumentException("there is already a step for " + type + " " + from);
        }
        return this;
    }

    public Raw upcast(Raw event) {
        var own = steps.getOrDefault(event.type(), new TreeMap<>());
        int newest = own.isEmpty() ? 1 : own.lastKey() + 1;
        if (event.version() > newest) {
            throw new IllegalStateException(event.type() + " " + event.version() + " is newer than this program");
        }
        Map<String, String> data = event.data();
        for (int version = event.version(); version < newest; version++) {
            var change = own.get(version);
            if (change == null) {
                throw new IllegalStateException("no step for " + event.type() + " " + version);
            }
            data = change.apply(new HashMap<>(data));
        }
        return new Raw(event.type(), newest, data);
    }
}
