package dojo;

import java.util.HashSet;
import java.util.Set;
import java.util.function.ToDoubleFunction;

record Sum(Range range) implements Expr {
    @Override
    public double eval(ToDoubleFunction<String> cells) {
        double total = 0;
        for (String name : range) {
            total += cells.applyAsDouble(name);
        }
        return total;
    }

    @Override
    public Set<String> refs() {
        var all = new HashSet<String>();
        range.forEach(all::add);
        return all;
    }
}
