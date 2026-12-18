package dojo;

/** Given to the fallback when an open breaker refused the call without making it. */
public class CallNotPermittedException extends RuntimeException {
    public CallNotPermittedException(String name) {
        super("circuit breaker " + name + " is open");
    }
}
