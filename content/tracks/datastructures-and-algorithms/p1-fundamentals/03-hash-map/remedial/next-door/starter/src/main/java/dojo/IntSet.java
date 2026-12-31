package dojo;

/** A set of ints with open addressing and linear probing. */
public class IntSet {
    private int[] values = new int[8];
    private boolean[] used = new boolean[8];

    /** The place where the search for a value starts. */
    private int home(int value) {
        return (value * 0x9E3779B9) >>> (32 - Integer.numberOfTrailingZeros(values.length));
    }

    /** Adds the value. False when it was there already. */
    public boolean add(int value) {
        throw new UnsupportedOperationException("todo add");
    }

    public boolean contains(int value) {
        throw new UnsupportedOperationException("todo contains");
    }

    public int size() {
        throw new UnsupportedOperationException("todo size");
    }

    public int places() {
        return values.length;
    }
}
