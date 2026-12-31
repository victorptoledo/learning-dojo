namespace Dojo.Events;

/// <summary>The working copies of the tables inside one transaction.</summary>
public sealed record Transaction(Dictionary<string, OrderRow> Orders, List<OutboxMessage> Outbox);

/// <summary>A tiny transactional database with two tables. Do not change it.</summary>
public sealed class Database
{
    private Dictionary<string, OrderRow> orders = [];
    private List<OutboxMessage> outbox = [];

    /// <summary>The committed orders.</summary>
    public IReadOnlyDictionary<string, OrderRow> Orders => orders;

    /// <summary>The committed outbox, oldest first.</summary>
    public IReadOnlyList<OutboxMessage> Outbox => outbox;

    /// <summary>Commits when the work returns normally; an exception throws every change away.</summary>
    public void InTransaction(Action<Transaction> work)
    {
        var tx = new Transaction(new Dictionary<string, OrderRow>(orders), [.. outbox]);
        work(tx);
        (orders, outbox) = (tx.Orders, tx.Outbox);
    }
}
