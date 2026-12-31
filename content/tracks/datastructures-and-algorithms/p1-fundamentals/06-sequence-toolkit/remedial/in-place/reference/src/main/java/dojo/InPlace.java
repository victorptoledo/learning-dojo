package dojo;

/** Changes in the array itself, without a copy. */
public class InPlace {
    /** Moves the different values to the front and returns how many there are. */
    public static int unique(int[] sorted) {
        int write = 0;
        for (int value : sorted) {
            if (write == 0 || value != sorted[write - 1]) {
                sorted[write++] = value;
            }
        }
        return write;
    }

    /** Moves the zeros to the end; the rest keeps its order. */
    public static void zerosLast(int[] values) {
        int write = 0;
        for (int value : values) {
            if (value != 0) {
                values[write++] = value;
            }
        }
        while (write < values.length) {
            values[write++] = 0;
        }
    }

    /** Merges b into the first {@code count} values of a, which has room for all. */
    public static void mergeInto(int[] a, int count, int[] b) {
        int fromA = count - 1;
        int fromB = b.length - 1;
        for (int write = a.length - 1; fromB >= 0; write--) {
            a[write] = fromA >= 0 && a[fromA] > b[fromB] ? a[fromA--] : b[fromB--];
        }
    }
}
