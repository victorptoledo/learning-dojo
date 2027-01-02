package dojo;

/** The source is not an expression; {@code pos} is where the problem was found. */
public class ParseError extends RuntimeException {
    private final int pos;

    public ParseError(String message, int pos) {
        super(message + " at position " + pos);
        this.pos = pos;
    }

    public int pos() {
        return pos;
    }
}
