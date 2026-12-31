package dojo;

/** The properties HTTP gives each method. */
public final class Methods {
    private Methods() {}

    /** Whether the method asks for no change of state. */
    public static boolean isSafe(Method method) {
        return switch (method) {
            case GET, HEAD, OPTIONS -> true;
            default -> false;
        };
    }

    /** Whether sending the request twice has the same intended effect as sending it once. */
    public static boolean isIdempotent(Method method) {
        return switch (method) {
            case POST, PATCH -> false;
            default -> true;
        };
    }

    /** Whether a client may resend the request after a timeout without asking anyone. */
    public static boolean mayRetry(Method method, boolean hasIdempotencyKey) {
        return isIdempotent(method) || hasIdempotencyKey;
    }
}
