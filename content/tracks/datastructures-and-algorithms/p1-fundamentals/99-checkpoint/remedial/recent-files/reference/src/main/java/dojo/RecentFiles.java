package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Keeps the files that were used last. */
public class RecentFiles {
    private static class Node {
        String name;
        String text;
        Node before;
        Node after;
    }

    private final int capacity;
    private final Map<String, Node> nodes = new HashMap<>();
    private final Node head = new Node();
    private final Node tail = new Node();

    public RecentFiles(int capacity) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity " + capacity);
        }
        this.capacity = capacity;
        head.after = tail;
        tail.before = head;
    }

    public String get(String name) {
        Node node = nodes.get(name);
        if (node == null) {
            return null;
        }
        unlink(node);
        linkFirst(node);
        return node.text;
    }

    public void put(String name, String text) {
        Node node = nodes.get(name);
        if (node == null) {
            node = new Node();
            node.name = name;
            nodes.put(name, node);
        } else {
            unlink(node);
        }
        node.text = text;
        linkFirst(node);
        if (nodes.size() > capacity) {
            Node oldest = tail.before;
            unlink(oldest);
            nodes.remove(oldest.name);
        }
    }

    /** The names, the last used first. */
    public List<String> names() {
        List<String> names = new ArrayList<>();
        for (Node node = head.after; node != tail; node = node.after) {
            names.add(node.name);
        }
        return names;
    }

    private static void unlink(Node node) {
        node.before.after = node.after;
        node.after.before = node.before;
    }

    private void linkFirst(Node node) {
        node.before = head;
        node.after = head.after;
        head.after.before = node;
        head.after = node;
    }
}
