package dojo;

/** The expression is well formed, but it has no value. */
public class EvalError extends RuntimeException {
    public EvalError(String message) {
        super(message);
    }
}
