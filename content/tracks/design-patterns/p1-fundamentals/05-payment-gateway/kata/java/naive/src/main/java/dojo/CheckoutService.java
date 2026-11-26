package dojo;

/**
 * Naive: checkout delegates to a gateway now, but it kept its old counters and a handy
 * constructor that wires the SDK itself, so it still knows the provider. The structure tests
 * must catch it.
 */
public class CheckoutService {
    private final PaymentGateway gateway;
    private int payments;

    public CheckoutService(PaymentGateway gateway) {
        this.gateway = gateway;
    }

    public CheckoutService(LegacyPayClient client) {
        this(new RetryingGateway(new LegacyPayAdapter(client), 3));
    }

    public Receipt pay(Payment payment) {
        if (payment.cents() <= 0) {
            throw new IllegalArgumentException("amount must be positive");
        }
        payments++;
        return gateway.charge(payment);
    }

    public int payments() {
        return payments;
    }
}
