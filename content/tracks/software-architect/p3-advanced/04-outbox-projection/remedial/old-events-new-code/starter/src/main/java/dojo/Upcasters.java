package dojo;

import java.util.Map;
import java.util.function.Function;

/** Translates old events to the newest version. */
public class Upcasters {
    public Upcasters add(String type, int from, Function<Map<String, String>, Map<String, String>> change) {
        throw new UnsupportedOperationException("todo add");
    }

    public Raw upcast(Raw event) {
        throw new UnsupportedOperationException("todo upcast");
    }
}
