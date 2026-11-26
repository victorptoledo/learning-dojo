namespace Dojo.Domain;

/// <summary>A bank account. Anyone can change its balance at any time.</summary>
public class Account(string id, string currency, long balanceCents)
{
    public string Id { get; } = id;

    public string Currency { get; } = currency;

    public long BalanceCents { get; set; } = balanceCents;
}
