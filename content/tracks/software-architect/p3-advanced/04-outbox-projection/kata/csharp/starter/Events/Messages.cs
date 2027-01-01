namespace Dojo.Events;

// The rows and events of the kata. Do not change them.

public enum OrderStatus
{
    Placed,
    Cancelled,
}

public sealed record OrderRow(string OrderId, string CustomerId, long AmountCents, OrderStatus Status);

public enum EventType
{
    OrderPlaced,
    OrderCancelled,
}

/// <summary>An integration event. The id is unique per event.</summary>
public sealed record Event(string Id, EventType Type, string OrderId, string CustomerId, long AmountCents);

/// <summary>A row of the outbox table.</summary>
public sealed record OutboxMessage(Event Event, bool Sent = false);

/// <summary>A message broker. Publishing may throw when it is down.</summary>
public interface IBroker
{
    void Publish(Event @event);
}

/// <summary>One row of the read model.</summary>
public sealed record CustomerSummary(string CustomerId, int OpenOrders, long OpenAmountCents);
