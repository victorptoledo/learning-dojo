package dojo;

import java.util.List;

/** A set of numbers from 0 to 63, one bit each. */
public record SmallSet(long bits) {
    public SmallSet with(int i) {
        throw new UnsupportedOperationException("todo with");
    }

    public SmallSet without(int i) {
        throw new UnsupportedOperationException("todo without");
    }

    public boolean contains(int i) {
        throw new UnsupportedOperationException("todo contains");
    }

    public int size() {
        throw new UnsupportedOperationException("todo size");
    }

    public SmallSet union(SmallSet other) {
        throw new UnsupportedOperationException("todo union");
    }

    public SmallSet intersection(SmallSet other) {
        throw new UnsupportedOperationException("todo intersection");
    }

    public SmallSet minus(SmallSet other) {
        throw new UnsupportedOperationException("todo minus");
    }

    public boolean isSubsetOf(SmallSet other) {
        throw new UnsupportedOperationException("todo isSubsetOf");
    }

    /** The numbers in order. */
    public List<Integer> toList() {
        throw new UnsupportedOperationException("todo toList");
    }

    /** All subsets, with falling bits. */
    public List<SmallSet> subsets() {
        throw new UnsupportedOperationException("todo subsets");
    }
}
