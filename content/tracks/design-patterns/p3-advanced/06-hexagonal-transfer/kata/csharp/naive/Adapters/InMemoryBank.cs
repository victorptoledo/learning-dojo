using Dojo.Domain;

namespace Dojo.Adapters;

/// <summary>Driven adapter: accounts in memory, with transactions that roll back by restoring a snapshot.</summary>
public sealed class InMemoryBank : IAccounts, ITransactions
{
    private Dictionary<string, Account> accounts = [];

    public void Open(Account account)
    {
        if (!accounts.TryAdd(account.Id, account))
        {
            throw new ArgumentException($"account exists: {account.Id}");
        }
    }

    public Account? Find(string id) => accounts.GetValueOrDefault(id);

    public void Save(Account account)
    {
        if (!accounts.ContainsKey(account.Id))
        {
            throw new ArgumentException($"unknown account: {account.Id}");
        }
        accounts[account.Id] = account;
    }

    public T InTransaction<T>(Func<T> work)
    {
        var snapshot = new Dictionary<string, Account>(accounts);
        try
        {
            return work();
        }
        catch
        {
            accounts = snapshot;
            throw;
        }
    }
}
