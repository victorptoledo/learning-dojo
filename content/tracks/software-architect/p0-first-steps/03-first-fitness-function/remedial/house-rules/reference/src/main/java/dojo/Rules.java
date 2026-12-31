package dojo;

import java.util.function.Predicate;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/** The words for writing a rule. */
public class Rules {
    public static Predicate<Type> all() {
        return type -> true;
    }

    public static Predicate<Type> inPackage(String pkg) {
        return type -> type.pkg().equals(pkg) || type.pkg().startsWith(pkg + ".");
    }

    public static Predicate<Type> named(String pattern) {
        Pattern regex = Pattern.compile(Stream.of(pattern.split("\\*", -1)).map(Pattern::quote).collect(Collectors.joining(".*")));
        return type -> regex.matcher(type.name()).matches();
    }

    public static Predicate<Type> ofKind(Type.Kind kind) {
        return type -> type.kind() == kind;
    }

    public static Predicate<Type> with(String annotation) {
        return type -> type.annotations().contains(annotation);
    }
}
