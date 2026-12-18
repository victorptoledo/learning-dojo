package dojo;

/** Given and correct: the handler your WebhookHandlerTest must pin down. Do not change it. */
public final class StandardHandler implements Handler {
    private final WebhookVerifier verifier;
    private final EventLog log;
    private final Alerts alerts;

    public StandardHandler(WebhookVerifier verifier, EventLog log, Alerts alerts) {
        this.verifier = verifier;
        this.log = log;
        this.alerts = alerts;
    }

    @Override
    public Outcome handle(String payload, String header) {
        return switch (verifier.verify(payload, header)) {
            case VALID -> {
                String eventId = Digests.sha256Hex(payload);
                if (log.seen(eventId)) {
                    yield Outcome.DUPLICATE;
                }
                log.record(eventId, payload);
                yield Outcome.ACCEPTED;
            }
            case FORGED -> {
                alerts.forgery(header);
                yield Outcome.REJECTED;
            }
            case STALE, MALFORMED -> Outcome.REJECTED;
        };
    }
}
