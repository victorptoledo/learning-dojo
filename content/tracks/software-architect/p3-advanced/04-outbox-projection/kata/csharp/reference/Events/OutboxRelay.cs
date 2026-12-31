namespace Dojo.Events;

/// <summary>Moves events from the outbox to the broker, at least once and in order.</summary>
public sealed class OutboxRelay(Database db, IBroker broker)
{
    /// <summary>Publishes the unsent messages and returns how many were published.</summary>
    public int Relay()
    {
        var published = 0;
        foreach (var (position, message) in db.Outbox.Index())
        {
            if (message.Sent)
            {
                continue;
            }

            try
            {
                broker.Publish(message.Event);
            }
            catch (Exception)
            {
                break;
            }

            db.InTransaction(tx => tx.Outbox[position] = message with { Sent = true });
            published++;
        }

        return published;
    }
}
