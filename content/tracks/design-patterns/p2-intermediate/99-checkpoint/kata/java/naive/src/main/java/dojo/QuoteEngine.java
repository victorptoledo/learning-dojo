package dojo;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Naive: the rules are steps and the listeners are observers, but the engine also takes the
 * audit log "for convenience" and writes to it itself. The structure tests must catch it.
 */
public final class QuoteEngine {
    private final List<PricingStep> steps;
    private final AuditLog audit;
    private final List<QuoteListener> listeners = new CopyOnWriteArrayList<>();
    private int failedNotifications;

    public QuoteEngine(List<PricingStep> steps) {
        this(steps, null);
    }

    public QuoteEngine(List<PricingStep> steps, AuditLog audit) {
        this.steps = List.copyOf(steps);
        this.audit = audit;
    }

    public Quote quote(QuoteRequest request) {
        Quote quote = new Quote(request.customer(), request.quantity() * request.unitCents(), List.of());
        for (PricingStep step : steps) {
            quote = step.apply(request, quote);
        }
        if (audit != null) {
            audit.record(request.customer() + " " + request.product() + " x" + request.quantity() + " = " + quote.cents());
        }
        for (QuoteListener listener : listeners) {
            try {
                listener.quoted(request, quote);
            } catch (RuntimeException e) {
                failedNotifications++;
            }
        }
        return quote;
    }

    public Subscription subscribe(QuoteListener listener) {
        listeners.add(listener);
        return () -> listeners.remove(listener);
    }

    public int failedNotifications() {
        return failedNotifications;
    }
}
