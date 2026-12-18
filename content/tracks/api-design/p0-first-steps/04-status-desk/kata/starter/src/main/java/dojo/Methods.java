package dojo;

/** The properties HTTP gives each method. */
public final class Methods {
    private Methods() {}

    /** Whether the method asks for no change of state. */
    public static boolean isSafe(Method method) {
        throw new UnsupportedOperationException("todo: isSafe");
    }

    /** Whether sending the request twice has the same intended effect as sending it once. */
    public static boolean isIdempotent(Method method) {
        throw new UnsupportedOperationException("todo: isIdempotent");
    }

    /** Whether a client may resend the request after a timeout without asking anyone. */
    public static boolean mayRetry(Method method, boolean hasIdempotencyKey) {
        throw new UnsupportedOperationException("todo: mayRetry");
    }
}
