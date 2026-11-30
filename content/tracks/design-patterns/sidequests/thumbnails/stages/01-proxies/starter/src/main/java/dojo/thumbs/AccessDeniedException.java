package dojo.thumbs;

/** Thrown by the guarded store when the user may not do what they asked. */
public final class AccessDeniedException extends RuntimeException {

    public AccessDeniedException(String message) {
        super(message);
    }
}
