namespace Dojo.Orders;

public enum OrderStatus
{
    Draft,
    Submitted,
    Cancelled,
}

/// <summary>The aggregate root: every change goes through a method that keeps the invariants.</summary>
public sealed class Order(OrderId id, CustomerId customerId, string currency)
{
    private const int MaxLines = 10;
    private const long LimitCents = 1_000_000;

    private readonly List<DomainEvent> events = [];
    private List<OrderLine> lines = [];

    public OrderId Id { get; } = id;

    public CustomerId CustomerId { get; } = customerId;

    public string Currency { get; } = Money.Zero(currency).Currency;

    public OrderStatus Status { get; private set; } = OrderStatus.Draft;

    public IReadOnlyList<OrderLine> Lines => [.. lines];

    public Money Total => TotalOf(lines);

    public void AddLine(string sku, int quantity, Money unitPrice)
    {
        RequireDraft();
        if (quantity < 1 || unitPrice.Currency != Currency)
        {
            throw new ArgumentException($"bad line for {sku}");
        }

        List<OrderLine> next = [.. lines];
        var at = next.FindIndex(line => line.Sku == sku);
        if (at < 0 && next.Count == MaxLines)
        {
            throw new InvalidOperationException("an order has at most 10 lines");
        }

        if (at < 0)
        {
            next.Add(new OrderLine(sku, quantity, unitPrice));
        }
        else if (next[at].UnitPrice == unitPrice)
        {
            next[at] = next[at] with { Quantity = checked(next[at].Quantity + quantity) };
        }
        else
        {
            throw new ArgumentException($"price changed for {sku}");
        }

        if (TotalOf(next).Cents > LimitCents)
        {
            throw new InvalidOperationException("order total above limit");
        }

        lines = next;
    }

    public void RemoveLine(string sku)
    {
        RequireDraft();
        if (lines.RemoveAll(line => line.Sku == sku) == 0)
        {
            throw new ArgumentException($"no line for {sku}");
        }
    }

    public void Submit()
    {
        RequireDraft();
        if (lines.Count == 0)
        {
            throw new InvalidOperationException("an empty order cannot be submitted");
        }

        Status = OrderStatus.Submitted;
        events.Add(new OrderSubmitted(Id, CustomerId, Total));
    }

    public void Cancel(string reason)
    {
        if (Status == OrderStatus.Cancelled)
        {
            throw new InvalidOperationException($"order is {Status}");
        }

        Status = OrderStatus.Cancelled;
        events.Add(new OrderCancelled(Id, reason));
    }

    public IReadOnlyList<DomainEvent> PullEvents()
    {
        DomainEvent[] pulled = [.. events];
        events.Clear();
        return pulled;
    }

    private void RequireDraft()
    {
        if (Status != OrderStatus.Draft)
        {
            throw new InvalidOperationException($"order is {Status}");
        }
    }

    private Money TotalOf(List<OrderLine> candidate) =>
        candidate.Aggregate(Money.Zero(Currency), (sum, line) => sum + line.Total);
}
