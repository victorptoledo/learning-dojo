package dojo.moderation;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Finds many banned words in one pass over a text (Aho-Corasick). See README.md. */
public final class WordFilter {

    private static final class Node {
        final Map<Character, Node> next = new HashMap<>();
        Node fail;
        Node output; // the nearest node on the fail chain that ends a word
        String word; // the word ending here, or null
    }

    private final Node root = new Node();

    public WordFilter(Collection<String> words) {
        if (words == null) {
            throw new IllegalArgumentException("words must not be null");
        }
        Set<String> unique = new LinkedHashSet<>();
        for (String word : words) {
            if (word == null || word.isEmpty()) {
                throw new IllegalArgumentException("words must not be null or empty");
            }
            unique.add(normalize(word));
        }
        for (String word : unique) {
            Node node = root;
            for (int i = 0; i < word.length(); i++) {
                node = node.next.computeIfAbsent(word.charAt(i), key -> new Node());
            }
            node.word = word;
        }
        ArrayDeque<Node> queue = new ArrayDeque<>();
        root.fail = root;
        for (Node child : root.next.values()) {
            child.fail = root;
            queue.add(child);
        }
        while (!queue.isEmpty()) {
            Node node = queue.poll();
            node.output = node.fail.word != null ? node.fail : node.fail.output;
            for (Map.Entry<Character, Node> edge : node.next.entrySet()) {
                Node child = edge.getValue();
                Node fail = node.fail;
                while (fail != root && !fail.next.containsKey(edge.getKey())) {
                    fail = fail.fail;
                }
                Node target = fail.next.get(edge.getKey());
                child.fail = target != null && target != child ? target : root;
                queue.add(child);
            }
        }
    }

    /** Folds A-Z to a-z; stage 2 also folds look-alike characters. */
    static char fold(char c) {
        switch (c) {
            case '0':
                return 'o';
            case '1':
            case '!':
                return 'i';
            case '3':
                return 'e';
            case '4':
            case '@':
                return 'a';
            case '5':
            case '$':
                return 's';
            case '7':
                return 't';
            default:
                break;
        }
        return c >= 'A' && c <= 'Z' ? (char) (c + ('a' - 'A')) : c;
    }

    static String normalize(String text) {
        char[] chars = text.toCharArray();
        for (int i = 0; i < chars.length; i++) {
            chars[i] = fold(chars[i]);
        }
        return new String(chars);
    }

    /** Every occurrence of every word, overlapping ones included, by start then by length. */
    public List<Match> findAll(String text) {
        List<Match> matches = new ArrayList<>();
        scan(text, (end, word) -> matches.add(new Match(end - word.length() + 1, word)));
        matches.sort(Comparator.comparingInt(Match::start).thenComparingInt(m -> m.word().length()));
        return matches;
    }

    public boolean containsAny(String text) {
        boolean[] found = new boolean[1];
        scan(text, (end, word) -> found[0] = true);
        return found[0];
    }

    private interface Hit {
        void at(int end, String word);
    }

    private void scan(String text, Hit hit) {
        if (text == null) {
            throw new IllegalArgumentException("text must not be null");
        }
        Node node = root;
        for (int i = 0; i < text.length(); i++) {
            char c = fold(text.charAt(i));
            while (node != root && !node.next.containsKey(c)) {
                node = node.fail;
            }
            node = node.next.getOrDefault(c, root);
            for (Node out = node.word != null ? node : node.output; out != null; out = out.output) {
                hit.at(i, out.word);
            }
        }
    }

    /** The text with every character covered by a match replaced by '*'. */
    public String mask(String text) {
        boolean[] covered = coverage(text);
        char[] out = text.toCharArray();
        for (int i = 0; i < out.length; i++) {
            if (covered[i]) {
                out[i] = '*';
            }
        }
        return new String(out);
    }

    /** How many characters of the text at least one match covers. */
    public int coveredLength(String text) {
        int count = 0;
        for (boolean c : coverage(text)) {
            if (c) {
                count++;
            }
        }
        return count;
    }

    /** A difference array over the matches: +1 where one starts, -1 after it ends. */
    private boolean[] coverage(String text) {
        int[] delta = new int[text.length() + 1];
        scan(text, (end, word) -> {
            delta[end - word.length() + 1]++;
            delta[end + 1]--;
        });
        boolean[] covered = new boolean[text.length()];
        int open = 0;
        for (int i = 0; i < covered.length; i++) {
            open += delta[i];
            covered[i] = open > 0;
        }
        return covered;
    }
}
