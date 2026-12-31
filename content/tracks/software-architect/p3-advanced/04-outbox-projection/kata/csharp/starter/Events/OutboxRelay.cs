namespace Dojo.Events;

/// <summary>Moves events from the outbox to the broker, at least once and in order.</summary>
public sealed class OutboxRelay(Database db, IBroker broker)
{
    /// <summary>Publishes the unsent messages and returns how many were published.</summary>
    public int Relay() => throw new NotImplementedException($"TODO: relay the outbox of {db} to {broker}");
}
