package dojo;

import java.util.function.Consumer;

/** One filter while it runs. It can remember things between two values. */
public interface Step<A, B> {
    void take(A value, Consumer<B> out);

    /** No more values will come. */
    default void finish(Consumer<B> out) {}
}
