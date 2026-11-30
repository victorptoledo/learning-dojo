package dojo.sessions;

/** A refused login or token. The message is the reason the README names, and the tests read it. */
public final class AuthException extends RuntimeException {

    public AuthException(String reason) {
        super(reason);
    }

    public String reason() {
        return getMessage();
    }
}
