package dojo;

/** One rule of the configuration. */
public record Location(Kind kind, String pattern, String target) {
    public enum Kind {
        EXACT,
        PREFIX,
        STRONG_PREFIX,
        REGEX,
        REGEX_ANY_CASE
    }
}
