namespace Dojo;

public sealed class CardDeclinedException(string message) : Exception(message);

public sealed class GatewayUnavailableException() : Exception("the card processor did not answer");

/// <summary>
/// The card processor. Written for you. Every successful or declined charge moves money (or at
/// least costs a fee), so the tests count them. Amounts ending in 13 are declined. It is slow, and
/// tests can make the next call fail as if the network dropped.
/// </summary>
public sealed class Gateway
{
    private int charges;
    private int refunds;
    private bool failNextCharge;

    public int Charges => charges;

    public int Refunds => refunds;

    /// <summary>Makes the next charge fail with GatewayUnavailableException without charging.</summary>
    public void FailNextCharge() => failNextCharge = true;

    /// <summary>Charges the account and returns the charge id.</summary>
    public async Task<string> ChargeAsync(PaymentRequest payment)
    {
        await Task.Delay(40);
        if (Interlocked.Exchange(ref failNextCharge, false))
        {
            throw new GatewayUnavailableException();
        }

        var number = Interlocked.Increment(ref charges);
        return payment.AmountCents % 100 == 13
            ? throw new CardDeclinedException($"card of {payment.Account} declined")
            : $"ch_{number}";
    }

    /// <summary>Refunds part or all of a charge and returns the refund id.</summary>
    public async Task<string> RefundAsync(RefundRequest refund)
    {
        await Task.Delay(40);
        return $"re_{Interlocked.Increment(ref refunds)}";
    }
}
