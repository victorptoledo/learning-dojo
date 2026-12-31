package dojo;

import java.util.Arrays;

/** A stack that grows. */
public final class Pile<T> {
    private Object[] values = new Object[8];
    private int size;

    public void push(T value) {
        if (size == values.length) {
            values = Arrays.copyOf(values, size * 2);
        }
        values[size] = value;
        size++;
    }

    /** Removes the last value and returns it, or null when the pile is empty. */
    @SuppressWarnings("unchecked")
    public T pop() {
        // todo: who still points to the value after this?
        if (size == 0) {
            return null;
        }
        size--;
        return (T) values[size];
    }

    /** Removes every value. */
    public void clear() {
        // todo: and after this?
        size = 0;
    }

    public int size() {
        return size;
    }
}
