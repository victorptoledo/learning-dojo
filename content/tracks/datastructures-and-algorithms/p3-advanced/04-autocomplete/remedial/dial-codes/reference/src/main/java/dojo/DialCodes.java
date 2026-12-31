package dojo;

import java.util.ArrayList;
import java.util.List;

/** A trie of digits that knows the place of every dial code. */
public class DialCodes {
    private static class Node {
        final Node[] children = new Node[10];
        String place;

        /** The child for a character, or null. */
        Node child(char digit) {
            return digit >= '0' && digit <= '9' ? children[digit - '0'] : null;
        }
    }

    private final Node root = new Node();

    public void add(String code, String place) {
        if (!code.matches("[0-9]+")) {
            throw new IllegalArgumentException("not a code: " + code);
        }
        Node node = root;
        for (char digit : code.toCharArray()) {
            if (node.child(digit) == null) {
                node.children[digit - '0'] = new Node();
            }
            node = node.child(digit);
        }
        node.place = place;
    }

    /** The place of the longest code that the number starts with, or null. */
    public String placeOf(String number) {
        String place = null;
        Node node = root;
        for (int i = 0; i < number.length(); i++) {
            node = node.child(number.charAt(i));
            if (node == null) {
                break;
            }
            if (node.place != null) {
                place = node.place;
            }
        }
        return place;
    }

    /** The codes that start with the prefix, in order. */
    public List<String> codesUnder(String prefix) {
        List<String> found = new ArrayList<>();
        Node node = root;
        for (int i = 0; i < prefix.length() && node != null; i++) {
            node = node.child(prefix.charAt(i));
        }
        collect(node, new StringBuilder(prefix), found);
        return found;
    }

    private static void collect(Node node, StringBuilder code, List<String> found) {
        if (node == null) {
            return;
        }
        if (node.place != null) {
            found.add(code.toString());
        }
        for (int digit = 0; digit < 10; digit++) {
            code.append(digit);
            collect(node.children[digit], code, found);
            code.setLength(code.length() - 1);
        }
    }
}
