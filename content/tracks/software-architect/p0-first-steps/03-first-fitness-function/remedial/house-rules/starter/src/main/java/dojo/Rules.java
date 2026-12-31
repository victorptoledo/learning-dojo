package dojo;

import java.util.function.Predicate;

/** The words for writing a rule. */
public class Rules {
    public static Predicate<Type> all() {
        throw new UnsupportedOperationException("todo all");
    }

    public static Predicate<Type> inPackage(String pkg) {
        throw new UnsupportedOperationException("todo inPackage");
    }

    public static Predicate<Type> named(String pattern) {
        throw new UnsupportedOperationException("todo named");
    }

    public static Predicate<Type> ofKind(Type.Kind kind) {
        throw new UnsupportedOperationException("todo ofKind");
    }

    public static Predicate<Type> with(String annotation) {
        throw new UnsupportedOperationException("todo with");
    }
}
