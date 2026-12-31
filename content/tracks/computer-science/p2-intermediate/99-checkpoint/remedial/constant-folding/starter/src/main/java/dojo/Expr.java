package dojo;

import java.util.Map;

/** A tree for calculations with whole numbers. */
public sealed interface Expr {
    record Num(long value) implements Expr {
        @Override
        public String toString() {
            return Long.toString(value);
        }
    }

    record Var(String name) implements Expr {
        @Override
        public String toString() {
            return name;
        }
    }

    /** op is one of + - * and /. */
    record Bin(char op, Expr left, Expr right) implements Expr {
        @Override
        public String toString() {
            return "(" + left + " " + op + " " + right + ")";
        }
    }

    /** What a program does with the tree when it runs. */
    static long run(Expr expr, Map<String, Long> values) {
        return switch (expr) {
            case Num(long value) -> value;
            case Var(String name) -> values.get(name);
            case Bin(char op, Expr left, Expr right) -> apply(op, run(left, values), run(right, values));
        };
    }

    static long apply(char op, long left, long right) {
        return switch (op) {
            case '+' -> left + right;
            case '-' -> left - right;
            case '*' -> left * right;
            case '/' -> left / right;
            default -> throw new IllegalArgumentException("operator " + op);
        };
    }
}
