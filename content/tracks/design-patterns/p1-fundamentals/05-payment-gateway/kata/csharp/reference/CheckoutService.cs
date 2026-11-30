namespace Dojo;

/// <summary>Takes payments at checkout through whatever gateway it is given.</summary>
public class CheckoutService(IPaymentGateway gateway)
{
    public Receipt Pay(Payment payment)
    {
        if (payment.Cents <= 0)
        {
            throw new ArgumentException("amount must be positive");
        }
        return gateway.Charge(payment);
    }
}
