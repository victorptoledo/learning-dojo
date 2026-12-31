package dojo;

import java.util.List;
import java.util.function.Predicate;

/** A rule about names and places. */
public class Rule {
    public static Rule of(String text, Predicate<Type> which, Predicate<Type> must) {
        throw new UnsupportedOperationException("todo of");
    }

    public List<String> check(List<Type> types) {
        throw new UnsupportedOperationException("todo check");
    }
}
