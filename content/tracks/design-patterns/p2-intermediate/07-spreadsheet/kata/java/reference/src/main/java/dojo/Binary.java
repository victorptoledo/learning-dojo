package dojo;

import java.util.HashSet;
import java.util.Set;
import java.util.function.ToDoubleFunction;

record Binary(char op, Expr left, Expr right) implements Expr {
    @Override
    public double eval(ToDoubleFunction<String> cells) {
        double a = left.eval(cells);
        double b = right.eval(cells);
        return switch (op) {
            case '+' -> a + b;
            case '-' -> a - b;
            case '*' -> a * b;
            default -> a / b;
        };
    }

    @Override
    public Set<String> refs() {
        var all = new HashSet<>(left.refs());
        all.addAll(right.refs());
        return all;
    }
}
