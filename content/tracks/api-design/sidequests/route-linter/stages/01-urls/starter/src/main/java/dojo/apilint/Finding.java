package dojo.apilint;

/** One problem the linter found: the line of the route, the rule and what is wrong. */
public record Finding(int line, String rule, String message) {

    @Override
    public String toString() {
        return "line " + line + ": " + rule + ": " + message;
    }
}
