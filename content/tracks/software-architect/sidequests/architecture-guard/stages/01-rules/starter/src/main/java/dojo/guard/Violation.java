package dojo.guard;

/** A dependency that breaks a rule. Its key identifies it in a baseline. */
public record Violation(String rule, String from, String to) {

    public String key() {
        return rule + ": " + from + " -> " + to;
    }
}
