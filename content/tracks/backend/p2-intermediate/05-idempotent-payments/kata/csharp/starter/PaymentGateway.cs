namespace Dojo;

/// <summary>The card processor. Every charge moves real money. Written for you.</summary>
public interface IPaymentGateway
{
    /// <summary>Charges the account and returns the charge id, or throws CardDeclinedException.</summary>
    Task<string> ChargeAsync(string account, long amountCents);
}

public sealed class CardDeclinedException(string message) : Exception(message);

/// <summary>Counts charges, declines amounts that end in 13, and is slow.</summary>
public sealed class FakeGateway : IPaymentGateway
{
    private int charges;

    public int Charges => Volatile.Read(ref charges);

    public async Task<string> ChargeAsync(string account, long amountCents)
    {
        await Task.Delay(50);
        var number = Interlocked.Increment(ref charges);
        return amountCents % 100 == 13
            ? throw new CardDeclinedException($"card declined for {account}")
            : $"ch_{number}";
    }
}
