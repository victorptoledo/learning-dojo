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
        if (size == 0) {
            return null;
        }
        size--;
        T value = (T) values[size];
        values[size] = null; // or the array keeps the value alive
        return value;
    }

    /** Removes every value. */
    public void clear() {
        Arrays.fill(values, 0, size, null);
        size = 0;
    }

    public int size() {
        return size;
    }
}
