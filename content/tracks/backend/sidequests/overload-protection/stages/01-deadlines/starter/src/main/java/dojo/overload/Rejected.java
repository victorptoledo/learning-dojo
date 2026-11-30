package dojo.overload;

/** Work refused to protect the service (an HTTP 503 or 504 upstream). The message is the reason the README names. */
public final class Rejected extends RuntimeException {

    public Rejected(String reason) {
        super(reason);
    }

    public String reason() {
        return getMessage();
    }
}
