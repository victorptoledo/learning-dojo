namespace Dojo;

/// <summary>
/// The bank, in memory. Written for you. Seeded with acc-1 (Ada, 100.00), acc-2 (Linus, 5.00) and
/// acc-3 (Grace, 20.00, frozen).
/// </summary>
public sealed class Bank
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, Account> accounts = new()
    {
        ["acc-1"] = new Account("acc-1", "Ada", 10_000, false),
        ["acc-2"] = new Account("acc-2", "Linus", 500, false),
        ["acc-3"] = new Account("acc-3", "Grace", 2_000, true),
    };

    private long nextWithdrawal = 1;

    public Account Account(string id)
    {
        lock (gate)
        {
            return accounts.GetValueOrDefault(id) ?? throw new AccountNotFoundException(id);
        }
    }

    public Withdrawal Withdraw(string accountId, long amountCents, string reference)
    {
        lock (gate)
        {
            var account = Account(accountId);
            if (amountCents == 666)
            {
                // A bug deep in a dependency: its message is not for clients.
                throw new InvalidOperationException("LedgerClient failed at 10.0.3.7:5432 (user=ledger_rw)");
            }

            if (account.Frozen)
            {
                throw new AccountFrozenException(accountId);
            }

            if (account.BalanceCents < amountCents)
            {
                throw new InsufficientFundsException(account.BalanceCents, amountCents);
            }

            var after = account with { BalanceCents = account.BalanceCents - amountCents };
            accounts[accountId] = after;
            return new Withdrawal(nextWithdrawal++, accountId, amountCents, reference, after.BalanceCents);
        }
    }
}
