package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Pattern;

/** The words of each context. */
public class Glossary {
    private static final Pattern WORD = Pattern.compile("[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+");

    private final Map<String, Set<String>> contextsOf = new TreeMap<>();
    /** For each context the wrong words with the right ones. */
    private final Map<String, Map<String, String>> corrections = new HashMap<>();

    public Glossary(List<Term> terms) {
        for (Term term : terms) {
            contextsOf.computeIfAbsent(term.word(), word -> new TreeSet<>()).add(term.context());
            Map<String, String> wrong = corrections.computeIfAbsent(term.context(), context -> new HashMap<>());
            for (String word : term.insteadOf()) {
                String other = wrong.put(word, term.word());
                if (other != null && !other.equals(term.word())) {
                    throw new IllegalArgumentException(word + " means " + other + " and " + term.word());
                }
            }
        }
        for (Term term : terms) {
            if (corrections.get(term.context()).containsKey(term.word())) {
                throw new IllegalArgumentException(term.word() + " is right and wrong in " + term.context());
            }
        }
    }

    public static List<String> words(String name) {
        return WORD.matcher(name).results().map(match -> match.group().toLowerCase(Locale.ROOT)).toList();
    }

    public List<String> check(String context, List<String> names) {
        Map<String, String> wrong = corrections.getOrDefault(context, Map.of());
        List<String> lines = new ArrayList<>();
        for (String name : names) {
            for (String word : words(name)) {
                String one = word.endsWith("s") ? word.substring(0, word.length() - 1) : word;
                if (wrong.containsKey(word)) {
                    lines.add(line(name, context, wrong.get(word), word));
                } else if (wrong.containsKey(one)) {
                    lines.add(line(name, context, wrong.get(one) + "s", word));
                }
            }
        }
        return lines;
    }

    private static String line(String name, String context, String right, String wrong) {
        return name + ": in " + context + ", say " + right + ", not " + wrong;
    }

    public Map<String, Set<String>> sameWord() {
        Map<String, Set<String>> shared = new TreeMap<>(contextsOf);
        shared.values().removeIf(contexts -> contexts.size() < 2);
        return shared;
    }
}
