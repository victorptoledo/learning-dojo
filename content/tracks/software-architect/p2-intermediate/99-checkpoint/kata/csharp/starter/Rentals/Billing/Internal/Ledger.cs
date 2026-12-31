namespace Dojo.Rentals.Billing.Internal;

/// <summary>One posted line. Do not change it.</summary>
public sealed record LedgerEntry(string Id, string CustomerId, string Reference, long AmountCents);

/// <summary>Billing's book of charges. Do not change it.</summary>
public sealed class Ledger
{
    private readonly List<LedgerEntry> entries = [];

    public IReadOnlyList<LedgerEntry> Entries => entries;

    public string Post(string customerId, string reference, long amountCents)
    {
        var id = $"CH-{entries.Count + 1}";
        entries.Add(new LedgerEntry(id, customerId, reference, amountCents));
        return id;
    }
}
