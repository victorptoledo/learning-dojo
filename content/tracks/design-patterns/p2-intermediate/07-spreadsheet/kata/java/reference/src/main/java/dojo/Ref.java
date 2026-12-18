package dojo;

import java.util.Set;
import java.util.function.ToDoubleFunction;

record Ref(String name) implements Expr {
    @Override
    public double eval(ToDoubleFunction<String> cells) {
        return cells.applyAsDouble(name);
    }

    @Override
    public Set<String> refs() {
        return Set.of(name);
    }
}
