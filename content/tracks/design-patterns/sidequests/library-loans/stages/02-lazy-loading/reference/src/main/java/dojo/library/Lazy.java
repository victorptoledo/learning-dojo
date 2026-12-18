package dojo.library;

import java.util.function.Supplier;

/** A value loaded on first use and then kept: a virtual proxy for one value. See README.md. */
public final class Lazy<T> implements Supplier<T> {

    private final Supplier<T> loader;
    private T value;
    private boolean loaded;

    public Lazy(Supplier<T> loader) {
        this.loader = loader;
    }

    @Override
    public T get() {
        if (!loaded) {
            set(loader.get());
        }
        return value;
    }

    public boolean isLoaded() {
        return loaded;
    }

    /** Fills the value from outside, as a batch load does; ignored once loaded. */
    public void set(T value) {
        if (!loaded) {
            this.value = value;
            loaded = true;
        }
    }
}
