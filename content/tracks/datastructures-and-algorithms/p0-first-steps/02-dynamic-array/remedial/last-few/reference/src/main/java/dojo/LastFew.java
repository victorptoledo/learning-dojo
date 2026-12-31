package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** The last values that were added, in an array that never grows. */
public class LastFew<T> {
    private final Object[] values;
    private int oldest;
    private int size;

    public LastFew(int capacity) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity " + capacity);
        }
        values = new Object[capacity];
    }

    public void add(T value) {
        if (size < values.length) {
            values[(oldest + size) % values.length] = value;
            size++;
        } else {
            values[oldest] = value;
            oldest = (oldest + 1) % values.length;
        }
    }

    /** The value at the index, counted from the oldest. */
    @SuppressWarnings("unchecked")
    public T get(int index) {
        Objects.checkIndex(index, size);
        return (T) values[(oldest + index) % values.length];
    }

    public int size() {
        return size;
    }

    /** From the oldest to the newest. */
    public List<T> toList() {
        List<T> list = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            list.add(get(i));
        }
        return list;
    }
}
