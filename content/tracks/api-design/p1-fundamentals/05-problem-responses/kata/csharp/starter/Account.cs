namespace Dojo;

/// <summary>A bank account. Balances are in cents.</summary>
public sealed record Account(string Id, string Owner, long BalanceCents, bool Frozen);

/// <summary>A withdrawal that went through.</summary>
public sealed record Withdrawal(long Id, string AccountId, long AmountCents, string Reference, long BalanceAfterCents);
