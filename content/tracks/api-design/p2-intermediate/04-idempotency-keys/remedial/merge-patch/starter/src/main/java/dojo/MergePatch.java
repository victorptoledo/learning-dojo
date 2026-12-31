package dojo;

/** JSON Merge Patch, RFC 7396. */
public class MergePatch {
    public static Object apply(Object target, Object patch) {
        throw new UnsupportedOperationException("todo apply");
    }

    /** The smallest patch that makes "to" out of "from". */
    public static Object diff(Object from, Object to) {
        throw new UnsupportedOperationException("todo diff");
    }

    /** Can a patch make this at all? */
    public static boolean canDiff(Object to) {
        throw new UnsupportedOperationException("todo canDiff");
    }
}
