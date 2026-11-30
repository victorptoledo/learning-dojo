namespace Dojo;

/// <summary>
/// Takes payments at checkout. It speaks the SDK's language directly, and retries and
/// counting are tangled into the same method, so none of it can be reused or reordered.
/// </summary>
public class CheckoutService(LegacyPayClient client)
{
    public int Successes { get; private set; }

    public int Failures { get; private set; }

    public Receipt Pay(Payment payment)
    {
        if (payment.Cents <= 0)
        {
            throw new ArgumentException("amount must be positive");
        }
        var amount = $"{payment.Cents / 100}.{payment.Cents % 100:00}";
        for (var attempt = 1; attempt <= 3; attempt++)
        {
            var status = client.Submit(payment.Account, amount, payment.Currency);
            if (status == LegacyPayClient.Ok)
            {
                Successes++;
                return new Receipt(client.LastReference, payment.Cents);
            }
            if (status == LegacyPayClient.Declined)
            {
                Failures++;
                throw new PaymentDeclinedException($"declined: {payment.Account}");
            }
        }
        Failures++;
        throw new GatewayUnavailableException("provider busy");
    }
}
