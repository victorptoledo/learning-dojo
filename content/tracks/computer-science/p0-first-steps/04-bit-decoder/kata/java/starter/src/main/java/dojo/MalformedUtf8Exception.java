package dojo;

/** Bytes that are not UTF-8, with the offset of the problem. */
public class MalformedUtf8Exception extends RuntimeException {
    private final int offset;

    public MalformedUtf8Exception(String problem, int offset) {
        super(problem + " at offset " + offset);
        this.offset = offset;
    }

    public int offset() {
        return offset;
    }
}
