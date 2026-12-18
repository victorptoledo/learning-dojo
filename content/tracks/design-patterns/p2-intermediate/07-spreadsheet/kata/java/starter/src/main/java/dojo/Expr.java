package dojo;

import java.util.Set;
import java.util.function.ToDoubleFunction;

/** A parsed formula. todo: one class per kind of expression (number, reference, operation, SUM). */
public interface Expr {
    double eval(ToDoubleFunction<String> cells);

    Set<String> refs();
}
