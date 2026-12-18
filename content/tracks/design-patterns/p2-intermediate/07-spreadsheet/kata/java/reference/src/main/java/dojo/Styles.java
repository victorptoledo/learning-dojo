package dojo;

import java.util.HashMap;
import java.util.Map;

/** The flyweight factory: one Style instance per distinct look. */
final class Styles {
    static final Style PLAIN_KEY = new Style(false, "black");

    private final Map<Style, Style> pool = new HashMap<>();

    Styles() {
        pool.put(PLAIN_KEY, PLAIN_KEY);
    }

    Style plain() {
        return pool.get(PLAIN_KEY);
    }

    Style of(boolean bold, String color) {
        return pool.computeIfAbsent(new Style(bold, color), key -> key);
    }

    int count() {
        return pool.size();
    }
}
