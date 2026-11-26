namespace Dojo;

/// <summary>A priced quote: who it is for, the final amount in cents and the adjustments applied, in order.</summary>
public sealed record Quote(string Customer, long Cents, IReadOnlyList<string> Adjustments);
