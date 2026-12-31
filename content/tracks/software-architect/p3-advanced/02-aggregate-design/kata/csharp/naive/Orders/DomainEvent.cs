namespace Dojo.Orders;

/// <summary>Something that happened to an order, in the past tense.</summary>
public abstract record DomainEvent;

public sealed record OrderSubmitted(OrderId OrderId, CustomerId CustomerId, Money Total) : DomainEvent;

public sealed record OrderCancelled(OrderId OrderId, string Reason) : DomainEvent;
