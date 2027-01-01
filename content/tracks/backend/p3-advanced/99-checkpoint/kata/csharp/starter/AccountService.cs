namespace Dojo;

/// <summary>What a user may do with their accounts.</summary>
public sealed class AccountService(Database database, EntrySearch search, ResilientRates rates)
{
    private readonly Database database = database;
    private readonly EntrySearch search = search;
    private readonly ResilientRates rates = rates;

    public AccountView Get(string user, long id) =>
        throw new NotImplementedException("todo show the account to its owner");

    public AccountView Rename(string user, long id, string nickname) =>
        throw new NotImplementedException("todo change the nickname, and nothing else");

    public IReadOnlyList<EntryView> Entries(string user, long id, string q, string sort, int size) =>
        throw new NotImplementedException("todo search the entries of the account");

    public Task<BalanceView> BalanceAsync(string user, long id, string currency) =>
        throw new NotImplementedException("todo convert the balance");
}
