namespace Dojo;

/// <summary>The event id is already in the table of processed events.</summary>
public sealed class DuplicateEventException(string eventId) : Exception($"the event {eventId} was already processed");

/// <summary>What a transaction reads and writes.</summary>
public sealed class Tables
{
    private readonly SortedDictionary<long, Order> orders;
    private readonly SortedDictionary<long, OutboxEvent> events;
    private readonly List<long> shipments;
    private readonly HashSet<string> processed;

    internal Tables(Tables? from = null)
    {
        orders = from is null ? [] : new SortedDictionary<long, Order>(from.orders);
        events = from is null ? [] : new SortedDictionary<long, OutboxEvent>(from.events);
        shipments = [.. from?.shipments ?? []];
        processed = [.. from?.processed ?? []];
    }

    public IReadOnlyList<Order> Orders => [.. orders.Values];

    /// <summary>Every event of the outbox, in the order they were written.</summary>
    public IReadOnlyList<OutboxEvent> Events => [.. events.Values];

    /// <summary>The order id of every shipment.</summary>
    public IReadOnlyList<long> Shipments => [.. shipments];

    public Order InsertOrder(string customer, long totalCents)
    {
        var order = new Order(orders.Count + 1, customer, totalCents);
        orders.Add(order.Id, order);
        return order;
    }

    public OutboxEvent InsertEvent(string type, string payload)
    {
        var written = new OutboxEvent(events.Count + 1, Guid.NewGuid().ToString(), type, payload);
        events.Add(written.Id, written);
        return written;
    }

    /// <summary>Replaces the event with the same id.</summary>
    public void SaveEvent(OutboxEvent changed) => events[changed.Id] = changed;

    public void InsertShipment(long orderId) => shipments.Add(orderId);

    /// <summary>Throws DuplicateEventException if the event id is already there.</summary>
    public void InsertProcessed(string eventId)
    {
        if (!processed.Add(eventId))
        {
            throw new DuplicateEventException(eventId);
        }
    }
}

/// <summary>A database in memory, with transactions. Written for you.</summary>
public sealed class Database
{
    private readonly SemaphoreSlim turn = new(1);
    private Tables committed = new();

    /// <summary>
    /// Commits what the work wrote when it finishes, and keeps nothing of it when it throws.
    /// Transactions run one at a time.
    /// </summary>
    public async Task<T> TransactionAsync<T>(Func<Tables, Task<T>> work)
    {
        await turn.WaitAsync();
        try
        {
            var tables = new Tables(committed);
            var result = await work(tables);
            committed = tables;
            return result;
        }
        finally
        {
            turn.Release();
        }
    }

    /// <summary>The same, for work that waits for nothing.</summary>
    public Task<T> TransactionAsync<T>(Func<Tables, T> work) =>
        TransactionAsync(tables => Task.FromResult(work(tables)));
}
