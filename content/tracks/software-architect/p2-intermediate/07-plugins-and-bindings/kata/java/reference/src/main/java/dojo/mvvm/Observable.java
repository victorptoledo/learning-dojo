package dojo.mvvm;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.function.Consumer;

/** A value a view can bind to. See README.md. */
public final class Observable<T> {
    private T value;
    private final List<Consumer<? super T>> listeners = new ArrayList<>();

    public Observable(T initial) {
        this.value = initial;
    }

    public T get() {
        return value;
    }

    public void set(T newValue) {
        if (Objects.equals(value, newValue)) {
            return;
        }
        value = newValue;
        for (Consumer<? super T> listener : List.copyOf(listeners)) {
            listener.accept(newValue);
        }
    }

    /** Calls the listener with the current value now and after every change; run the result to unsubscribe. */
    public Runnable subscribe(Consumer<? super T> listener) {
        listeners.add(listener);
        listener.accept(value);
        return () -> listeners.remove(listener);
    }
}
