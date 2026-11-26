using static Dojo.OrderState;

namespace Dojo;

/// <summary>
/// Naive: the states are records and the transitions are delegated, but Describe() asks the
/// state what it is with is checks. The structure tests must catch it.
/// </summary>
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

    public string Describe()
    {
        if (state is Paid paid) return $"{id}: paid {Money(paid.TotalCents)}";
        if (state is Shipped shipped) return $"{id}: shipped with {shipped.Tracking}";
        if (state is Delivered delivered) return $"{id}: delivered with {delivered.Tracking}";
        if (state is Cancelled cancelled) return $"{id}: cancelled ({cancelled.Reason}), refunded {Money(cancelled.RefundedCents)}";
        return $"{id}: created";
    }

    private void MoveTo(OrderState next)
    {
        state = next;
        history.Add(next);
    }

    private static string Money(long cents) => $"{cents / 100}.{cents % 100:00}";
}
