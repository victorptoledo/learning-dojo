namespace Dojo;

/// <summary>Publishes the events of the outbox. A scheduler would call it every second.</summary>
public sealed class OutboxRelay(Database db, IMessageBroker broker, TimeProvider clock)
{
    /// <summary>Publishes the next pending events in order, and stops at the first failure.</summary>
    public Task<RelayResult> PublishPendingAsync(int batchSize) =>
        db.TransactionAsync(async tables =>
        {
            var pending = tables.Events.Where(waiting => waiting is { PublishedAt: null, IsDead: false });
            var published = 0;
            foreach (var next in pending.Take(batchSize))
            {
                try
                {
                    await broker.PublishAsync(new Message(next.EventId, next.Type, next.Payload));
                }
                catch (BrokerUnavailableException)
                {
                    tables.SaveEvent(next.Failed());
                    return new RelayResult(published, Failed: true);
                }

                tables.SaveEvent(next.Published(clock.GetUtcNow()));
                published++;
            }

            return new RelayResult(published, Failed: false);
        });
}
