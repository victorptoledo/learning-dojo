namespace Dojo;

public sealed class GatewayUnavailableException() : Exception("the card processor did not answer within 10 s");

/// <summary>
/// The card processor. Written for you. It is slow, and every charge moves money, so the tests
/// count them. They can make the next call fail, and then nothing is charged.
/// </summary>
public sealed class PaymentGateway
{
    private int charges;
    private bool failNext;
    private bool breakNext;

    public int Charges => charges;

    /// <summary>The next charge fails with GatewayUnavailableException, as if the provider were down.</summary>
    public void FailNext() => failNext = true;

    /// <summary>The next charge fails as if our own payments database had a bug.</summary>
    public void BreakNext() => breakNext = true;

    /// <summary>Charges the amount and returns the charge id.</summary>
    public async Task<string> ChargeAsync(Invoice invoice, long amountCents)
    {
        await Task.Delay(20);
        if (Interlocked.Exchange(ref failNext, false))
        {
            throw new GatewayUnavailableException();
        }

        if (Interlocked.Exchange(ref breakNext, false))
        {
            const string Address = "Host=10.0.3.7;Database=payments;Username=billing_rw";
            throw new InvalidOperationException($"connection pool exhausted: {Address} (invoice {invoice.Id})");
        }

        return $"ch_{Interlocked.Increment(ref charges)}";
    }
}
