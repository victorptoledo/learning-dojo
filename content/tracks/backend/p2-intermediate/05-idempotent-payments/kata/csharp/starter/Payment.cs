namespace Dojo;

public sealed record Payment(long Id, string Account, long AmountCents, string ChargeId);

/// <summary>The body of POST /payments. A field that is not in the JSON is null.</summary>
public sealed record PaymentRequest(string? Account, long? AmountCents)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public Charge Validated() =>
        string.IsNullOrWhiteSpace(Account) || AmountCents is not > 0
            ? throw new BadHttpRequestException("send an account that is not blank, and an amountCents above 0")
            : new Charge(Account.Trim(), AmountCents.Value);
}

/// <summary>What to charge. Two requests are "the same" when their fingerprints are equal.</summary>
public sealed record Charge(string Account, long AmountCents)
{
    public string Fingerprint => $"{Account}:{AmountCents}";
}

/// <summary>The payment, and whether it was made by an earlier request.</summary>
public sealed record Outcome(Payment Payment, bool Replayed);
