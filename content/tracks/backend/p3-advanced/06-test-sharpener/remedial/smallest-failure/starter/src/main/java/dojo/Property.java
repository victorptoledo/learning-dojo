package dojo;

import java.util.List;
import java.util.Optional;
import java.util.function.Predicate;

/** Looks for a small list that breaks a rule. */
public class Property {
    public static Optional<List<Integer>> counterexample(Predicate<List<Integer>> holds, long seed) {
        throw new UnsupportedOperationException("todo counterexample");
    }

    public static List<Integer> shrink(List<Integer> bad, Predicate<List<Integer>> holds) {
        throw new UnsupportedOperationException("todo shrink");
    }
}
