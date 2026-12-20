package dojo;

/** Given: where your tests get the Handler they test. Always use HandlerFactory.create(...). */
public final class HandlerFactory {
    /** Builds a handler from its collaborators. */
    @FunctionalInterface
    public interface Maker {
        Handler make(WebhookVerifier verifier, EventLog log, Alerts alerts);
    }

    private static Maker override;

    private HandlerFactory() {
    }

    public static Handler create(WebhookVerifier verifier, EventLog log, Alerts alerts) {
        return override != null ? override.make(verifier, log, alerts) : new StandardHandler(verifier, log, alerts);
    }

    /** Used by the grading tests to run your tests against other implementations. */
    public static void override(Maker maker) {
        override = maker;
    }
}
