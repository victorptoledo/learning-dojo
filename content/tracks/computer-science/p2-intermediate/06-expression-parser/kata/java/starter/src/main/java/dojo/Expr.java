package dojo;

import java.util.List;
import java.util.Map;

/** A lexer, a recursive-descent parser and a tree-walking evaluator for arithmetic expressions. */
public final class Expr {
    private Expr() {}

    /** The tokens of the source, ending with an EOF token. */
    public static List<Token> tokenize(String source) {
        throw new UnsupportedOperationException("todo: write tokenize()");
    }

    /** The tree of a whole expression. */
    public static Node parse(String source) {
        throw new UnsupportedOperationException("todo: write parse()");
    }

    /** The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b). */
    public static String toSexpr(Node node) {
        throw new UnsupportedOperationException("todo: write toSexpr()");
    }

    /** The value of a tree, with variables from env and the functions of Builtins. */
    public static double evaluate(Node node, Map<String, Double> env) {
        throw new UnsupportedOperationException("todo: write evaluate()");
    }
}
