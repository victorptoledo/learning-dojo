package dojo;

import java.util.ArrayList;
import java.util.List;

/** A set of numbers from 0 to 63, one bit each. */
public record SmallSet(long bits) {
    private static long bit(int i) {
        if (i < 0 || i > 63) {
            throw new IllegalArgumentException("not from 0 to 63: " + i);
        }
        return 1L << i;
    }

    public SmallSet with(int i) {
        return new SmallSet(bits | bit(i));
    }

    public SmallSet without(int i) {
        return new SmallSet(bits & ~bit(i));
    }

    public boolean contains(int i) {
        return (bits & bit(i)) != 0;
    }

    public int size() {
        return Long.bitCount(bits);
    }

    public SmallSet union(SmallSet other) {
        return new SmallSet(bits | other.bits);
    }

    public SmallSet intersection(SmallSet other) {
        return new SmallSet(bits & other.bits);
    }

    public SmallSet minus(SmallSet other) {
        return new SmallSet(bits & ~other.bits);
    }

    public boolean isSubsetOf(SmallSet other) {
        return (bits & ~other.bits) == 0;
    }

    /** The numbers in order. */
    public List<Integer> toList() {
        List<Integer> numbers = new ArrayList<>();
        for (long left = bits; left != 0; left &= left - 1) {
            numbers.add(Long.numberOfTrailingZeros(left));
        }
        return numbers;
    }

    /** All subsets, with falling bits. */
    public List<SmallSet> subsets() {
        List<SmallSet> subsets = new ArrayList<>();
        for (long sub = bits; sub != 0; sub = (sub - 1) & bits) {
            subsets.add(new SmallSet(sub));
        }
        subsets.add(new SmallSet(0));
        return subsets;
    }
}
