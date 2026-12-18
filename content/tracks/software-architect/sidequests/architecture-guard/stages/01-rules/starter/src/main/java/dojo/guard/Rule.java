package dojo.guard;

import java.util.List;

/**
 * An architecture rule over class names. A pattern ending in ".." matches a package and its
 * subpackages ("shop.domain.." matches "shop.domain.Order" and "shop.domain.model.Id"); any other
 * pattern matches one class exactly.
 */
public record Rule(String name, Kind kind, String from, List<String> targets) {

    public enum Kind { FORBID, ONLY }

    public Rule {
        targets = List.copyOf(targets);
    }

    /** Classes matching `from` must not use classes matching `to`. */
    public static Rule forbid(String name, String from, String to) {
        return new Rule(name, Kind.FORBID, from, List.of(to));
    }

    /** Classes matching `from` may use only classes matching `from` itself or one of `allowed`. */
    public static Rule only(String name, String from, String... allowed) {
        return new Rule(name, Kind.ONLY, from, List.of(allowed));
    }
}
