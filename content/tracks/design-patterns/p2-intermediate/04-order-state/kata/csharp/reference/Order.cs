using System.Diagnostics;
using static Dojo.OrderState;

namespace Dojo;

/// <summary>An order delegates every transition to its current state and keeps the states it went through.</summary>
public class Order
{
    private readonly string id;
    private readonly List<OrderState> history = [];
    private OrderState state;

    public Order(string id, long totalCents)
    {
        this.id = id;
        state = new Created(totalCents);
        history.Add(state);
    }

    public OrderState State => state;

    public IReadOnlyList<OrderState> History => history.AsReadOnly();

    public string Status => state.Name.ToUpperInvariant();

    public void Pay() => MoveTo(state.Pay());

    public void Ship(string? tracking) => MoveTo(state.Ship(tracking));

    public void Deliver() => MoveTo(state.Deliver());

    public void Cancel(string reason) => MoveTo(state.Cancel(reason));

    public string Describe() => $"{id}: " + state switch
    {
        Created => "created",
        Paid paid => $"paid {Money(paid.TotalCents)}",
        Shipped shipped => $"shipped with {shipped.Tracking}",
        Delivered delivered => $"delivered with {delivered.Tracking}",
        Cancelled cancelled => $"cancelled ({cancelled.Reason}), refunded {Money(cancelled.RefundedCents)}",
        _ => throw new UnreachableException("OrderState has exactly five states"),
    };

    private void MoveTo(OrderState next)
    {
        state = next;
        history.Add(next);
    }

    private static string Money(long cents) => $"{cents / 100}.{cents % 100:00}";
}
