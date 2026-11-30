namespace Dojo;

/// <summary>Adapter: makes the 2011 SDK look like an <see cref="IPaymentGateway"/>. The only class that knows it.</summary>
public sealed class LegacyPayAdapter(LegacyPayClient client) : IPaymentGateway
{
    public Receipt Charge(Payment payment)
    {
        var amount = $"{payment.Cents / 100}.{payment.Cents % 100:00}";
        var status = client.Submit(payment.Account, amount, payment.Currency);
        return status switch
        {
            LegacyPayClient.Ok => new Receipt(client.LastReference, payment.Cents),
            LegacyPayClient.Declined => throw new PaymentDeclinedException($"declined: {payment.Account}"),
            LegacyPayClient.Busy => throw new GatewayUnavailableException("provider busy"),
            _ => throw new GatewayUnavailableException($"unknown provider status {status}"),
        };
    }
}
