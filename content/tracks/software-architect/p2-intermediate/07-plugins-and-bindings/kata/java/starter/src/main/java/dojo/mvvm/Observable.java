package dojo.mvvm;

import java.util.function.Consumer;

/** A value a view can bind to. See README.md. */
public final class Observable<T> {
    private T value;

    public Observable(T initial) {
        this.value = initial;
    }

    public T get() {
        return value;
    }

    public void set(T newValue) {
        this.value = newValue;
    }

    /** Calls the listener with the current value now and after every change; run the result to unsubscribe. */
    public Runnable subscribe(Consumer<? super T> listener) {
        return () -> { };
    }
}
