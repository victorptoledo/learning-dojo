package dojo;

import java.util.Set;
import java.util.function.ToDoubleFunction;

/** A parsed formula: each kind of expression is its own class (Interpreter). */
public sealed interface Expr permits Num, Ref, Binary, Sum {
    double eval(ToDoubleFunction<String> cells);

    Set<String> refs();
}
