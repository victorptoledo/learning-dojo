namespace Dojo;

/// <summary>Publishes the events of the outbox. A scheduler would call it every second.</summary>
public sealed class OutboxRelay(Database db, IMessageBroker broker, TimeProvider clock)
{
    private readonly Database db = db;
    private readonly IMessageBroker broker = broker;
    private readonly TimeProvider clock = clock;

    /// <summary>Publishes the next pending events in order, and stops at the first failure.</summary>
    public Task<RelayResult> PublishPendingAsync(int batchSize) =>
        throw new NotImplementedException("todo publish the pending events in order");
}
