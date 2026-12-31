package dojo;

/** A line that is not a result. Its message is "line 3: reason". */
public class BadResultException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final int line;

    public BadResultException(int line, String reason, Throwable cause) {
        super("line " + line + ": " + reason, cause);
        this.line = line;
    }

    public int line() {
        return line;
    }
}
