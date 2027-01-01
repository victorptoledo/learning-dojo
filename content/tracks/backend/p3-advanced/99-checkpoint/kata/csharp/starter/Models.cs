namespace Dojo;

/// <summary>A bank account. Only the nickname is the client's to change; the rest belongs to the bank.
/// The owner is the X-User that the gateway sends.</summary>
public sealed record Account(
    long Id, string Owner, string Nickname, string Currency, long BalanceCents, long OverdraftLimitCents);

/// <summary>What a client sees of an account: not the owner, not the overdraft limit.</summary>
public sealed record AccountView(long Id, string Nickname, string Currency, long BalanceCents)
{
    public static AccountView Of(Account account) =>
        new(account.Id, account.Nickname, account.Currency, account.BalanceCents);
}

/// <summary>The only thing a client may change on an account.</summary>
public sealed record AccountUpdate(string? Nickname)
{
    /// <summary>The new nickname, or a 400.</summary>
    public string Validated() =>
        !string.IsNullOrWhiteSpace(Nickname) && Nickname.Length <= 40
            ? Nickname
            : throw StatementsException.BadRequest("nickname must have 1 to 40 characters");
}

/// <summary>One line of a statement; the amount is in cents, negative for money going out.</summary>
public sealed record EntryView(long Id, DateOnly BookedOn, string Description, long Amount);

/// <summary>The balance converted to a currency; stale when it was converted with an old rate.</summary>
public sealed record BalanceView(string Currency, long AmountCents, bool Stale);

/// <summary>A rate, and whether it is an old one because the rates service could not answer.</summary>
public sealed record RateQuote(decimal Rate, bool Stale);

/// <summary>The availability over the window, and what it means for the error budget.</summary>
public sealed record SloReport(
    int Total, int Good, double Availability, double BurnRate, double BudgetRemaining, bool Paging);
