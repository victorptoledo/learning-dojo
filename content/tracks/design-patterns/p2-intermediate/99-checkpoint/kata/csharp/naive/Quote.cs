namespace Dojo;

/// <summary>A priced quote: who it is for, the final amount in cents and the adjustments applied, in order.</summary>
public sealed record Quote(string Customer, long Cents, IReadOnlyList<string> Adjustments)
{
    /// <summary>A copy with a new amount and one more adjustment.</summary>
    public Quote Adjusted(long newCents, string adjustment) => this with { Cents = newCents, Adjustments = [.. Adjustments, adjustment] };
}
