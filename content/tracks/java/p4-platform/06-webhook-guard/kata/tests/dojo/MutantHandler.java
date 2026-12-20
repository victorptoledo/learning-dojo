package dojo;

/** StandardHandler with one bug, chosen by name. */
final class MutantHandler implements Handler {
    private final String bug;
    private final WebhookVerifier verifier;
    private final EventLog log;
    private final Alerts alerts;

    MutantHandler(String bug, WebhookVerifier verifier, EventLog log, Alerts alerts) {
        this.bug = bug;
        this.verifier = verifier;
        this.log = log;
        this.alerts = alerts;
    }

    @Override
    public Outcome handle(String payload, String header) {
        Verdict verdict = verifier.verify(payload, header);
        if (bug.equals("accept-stale") && verdict == Verdict.STALE) {
            verdict = Verdict.VALID;
        }
        return switch (verdict) {
            case VALID -> {
                String eventId = Digests.sha256Hex(bug.equals("wrong-id") ? header : payload);
                if (log.seen(eventId)) {
                    if (bug.equals("duplicate-recorded")) {
                        log.record(eventId, payload);
                    }
                    yield Outcome.DUPLICATE;
                }
                log.record(eventId, payload);
                yield Outcome.ACCEPTED;
            }
            case FORGED -> {
                if (!bug.equals("no-alert")) {
                    alerts.forgery(header);
                }
                yield Outcome.REJECTED;
            }
            case STALE, MALFORMED -> {
                if (bug.equals("alert-on-stale")) {
                    alerts.forgery(header);
                }
                yield Outcome.REJECTED;
            }
        };
    }
}
