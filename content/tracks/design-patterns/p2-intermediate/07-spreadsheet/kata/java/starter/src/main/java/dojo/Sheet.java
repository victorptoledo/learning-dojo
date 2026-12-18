package dojo;

import java.util.List;

public final class Sheet {
    /** Sets a cell to a number, a formula starting with '=', or "" to clear it, and returns the cells whose value changed. */
    public List<String> set(String name, String input) {
        throw new UnsupportedOperationException("todo");
    }

    public double value(String name) {
        throw new UnsupportedOperationException("todo");
    }

    public String input(String name) {
        throw new UnsupportedOperationException("todo");
    }

    public Snapshot save() {
        throw new UnsupportedOperationException("todo");
    }

    public void restore(Snapshot snapshot) {
        throw new UnsupportedOperationException("todo");
    }

    public void style(String name, boolean bold, String color) {
        throw new UnsupportedOperationException("todo");
    }

    public Style styleOf(String name) {
        throw new UnsupportedOperationException("todo");
    }

    public int distinctStyles() {
        throw new UnsupportedOperationException("todo");
    }
}
