namespace Dojo.Domain;

/// <summary>A bank account as a value: changes give a new account.</summary>
public sealed record Account(string Id, string Currency, long BalanceCents)
{
    public Account Withdraw(long cents) =>
        cents > BalanceCents
            ? throw new InsufficientFundsException($"insufficient funds in {Id}")
            : this with { BalanceCents = BalanceCents - cents };

    public Account Deposit(long cents) => this with { BalanceCents = BalanceCents + cents };
}

/// <summary>What a completed transfer did.</summary>
public sealed record Transfer(string From, string To, long DebitedCents, long CreditedCents, decimal Rate);
