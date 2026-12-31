package dojo;

import java.util.List;
import java.util.function.Predicate;

/** A rule about names and places. */
public class Rule {
    private final String text;
    private final Predicate<Type> which;
    private final Predicate<Type> must;

    private Rule(String text, Predicate<Type> which, Predicate<Type> must) {
        this.text = text;
        this.which = which;
        this.must = must;
    }

    public static Rule of(String text, Predicate<Type> which, Predicate<Type> must) {
        return new Rule(text, which, must);
    }

    public List<String> check(List<Type> types) {
        List<Type> checked = types.stream().filter(which).toList();
        if (checked.isEmpty()) {
            return List.of("rule without types: " + text);
        }
        return checked.stream().filter(must.negate()).map(type -> type.pkg() + "." + type.name() + ": " + text).sorted().toList();
    }
}
