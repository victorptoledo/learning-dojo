package dojo;

import java.util.Map;
import java.util.function.ToDoubleFunction;
import java.util.stream.DoubleStream;

/** The functions an expression can call. */
public final class Builtins {
    /** A function of {@code minArgs} to {@code maxArgs} numbers. */
    public record Builtin(int minArgs, int maxArgs, ToDoubleFunction<double[]> function) {}

    public static final Map<String, Builtin> ALL = Map.of(
            "abs", new Builtin(1, 1, args -> Math.abs(args[0])),
            "sqrt", new Builtin(1, 1, args -> Math.sqrt(args[0])),
            "min", new Builtin(1, Integer.MAX_VALUE, args -> DoubleStream.of(args).min().orElseThrow()),
            "max", new Builtin(1, Integer.MAX_VALUE, args -> DoubleStream.of(args).max().orElseThrow()));

    private Builtins() {}
}
