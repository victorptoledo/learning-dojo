package dojo;

/** Naive: wires the audit log straight into the engine. */
public class QuoteService {
    private final QuoteEngine engine;

    public QuoteService(AuditLog audit, SalesTeamMail mail) {
        engine = new QuoteEngine(PricingSteps.standard(), audit);
        engine.subscribe((request, quote) -> {
            if (quote.cents() > 100_000) {
                mail.send("Big quote for " + request.customer() + ": " + quote.cents());
            }
        });
    }

    public Quote quote(String customer, String product, int quantity, long unitCents,
                       boolean vip, String coupon, boolean express) {
        return engine.quote(QuoteRequest.builder()
                .customer(customer).product(product).quantity(quantity).unitCents(unitCents)
                .vip(vip).coupon(coupon).express(express)
                .build());
    }
}
