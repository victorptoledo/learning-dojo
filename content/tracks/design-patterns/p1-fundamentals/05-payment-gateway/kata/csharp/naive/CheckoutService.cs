namespace Dojo;

/// <summary>
/// Naive: checkout delegates to a gateway now, but it kept its old counter and a handy
/// constructor that wires the SDK itself, so it still knows the provider. The structure tests
/// must catch it.
/// </summary>
public class CheckoutService(IPaymentGateway gateway)
{
    public CheckoutService(LegacyPayClient client) : this(new RetryingGateway(new LegacyPayAdapter(client), 3))
    {
    }

    public int Payments { get; private set; }

    public Receipt Pay(Payment payment)
    {
        if (payment.Cents <= 0)
        {
            throw new ArgumentException("amount must be positive");
        }
        Payments++;
        return gateway.Charge(payment);
    }
}
