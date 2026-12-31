package dojo;

/** A set of ints with open addressing and linear probing. */
public class IntSet {
    private int[] values = new int[8];
    private boolean[] used = new boolean[8];
    private int size;

    /** The place where the search for a value starts. */
    private int home(int value) {
        return (value * 0x9E3779B9) >>> (32 - Integer.numberOfTrailingZeros(values.length));
    }

    /** The place of the value, or the empty place where it would go. */
    private int find(int value) {
        int at = home(value);
        while (used[at] && values[at] != value) {
            at = (at + 1) & (values.length - 1);
        }
        return at;
    }

    /** Adds the value. False when it was there already. */
    public boolean add(int value) {
        int at = find(value);
        if (used[at]) {
            return false;
        }
        used[at] = true;
        values[at] = value;
        size++;
        if (size * 2 > values.length) {
            grow();
        }
        return true;
    }

    private void grow() {
        int[] oldValues = values;
        boolean[] oldUsed = used;
        values = new int[oldValues.length * 2];
        used = new boolean[oldValues.length * 2];
        for (int i = 0; i < oldValues.length; i++) {
            if (oldUsed[i]) {
                int at = find(oldValues[i]);
                used[at] = true;
                values[at] = oldValues[i];
            }
        }
    }

    public boolean contains(int value) {
        return used[find(value)];
    }

    public int size() {
        return size;
    }

    public int places() {
        return values.length;
    }
}
