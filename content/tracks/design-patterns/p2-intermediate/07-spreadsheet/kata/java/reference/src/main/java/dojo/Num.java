package dojo;

import java.util.Set;
import java.util.function.ToDoubleFunction;

record Num(double value) implements Expr {
    @Override
    public double eval(ToDoubleFunction<String> cells) {
        return value;
    }

    @Override
    public Set<String> refs() {
        return Set.of();
    }
}
