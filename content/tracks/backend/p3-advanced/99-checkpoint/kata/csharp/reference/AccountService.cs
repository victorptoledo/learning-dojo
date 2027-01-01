namespace Dojo;

/// <summary>What a user may do with their accounts.</summary>
public sealed class AccountService(Database database, EntrySearch search, ResilientRates rates)
{
    public AccountView Get(string user, long id) => AccountView.Of(Owned(user, id));

    public AccountView Rename(string user, long id, string nickname)
    {
        var account = Owned(user, id);
        database.RenameAccount(id, nickname);
        return AccountView.Of(account with { Nickname = nickname });
    }

    public IReadOnlyList<EntryView> Entries(string user, long id, string q, string sort, int size)
    {
        Owned(user, id);
        return search.Find(id, q, sort, size);
    }

    public async Task<BalanceView> BalanceAsync(string user, long id, string currency)
    {
        var account = Owned(user, id);
        var quote = await rates.RateAsync(account.Currency, currency);
        var amount = decimal.Round(account.BalanceCents * quote.Rate, MidpointRounding.ToEven);
        return new BalanceView(currency, (long)amount, quote.Stale);
    }

    /// <summary>The account if it exists and belongs to the user; the same 404 otherwise (BOLA).</summary>
    private Account Owned(string user, long id) =>
        database.FindAccount(id) is { } account && account.Owner == user
            ? account
            : throw StatementsException.AccountNotFound();
}
