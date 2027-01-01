namespace Dojo.Shop.Orders;

public enum OrderStatus
{
    Placed,
    Invoiced,
    Paid,
}

/// <summary>One product in an order.</summary>
public sealed record OrderLine(string Sku, int Quantity, long UnitPriceCents);

/// <summary>An order and where it is in its life.</summary>
public sealed class Order
{
    public Order(string id, string customer, params IReadOnlyList<OrderLine> lines)
    {
        if (lines.Count == 0 || lines.Any(line => line.Quantity <= 0 || line.UnitPriceCents < 0))
        {
            throw new ArgumentException("an order needs lines with a quantity and a price");
        }

        (Id, Customer, Lines) = (id, customer, [.. lines]);
    }

    public string Id { get; }

    public string Customer { get; }

    public IReadOnlyList<OrderLine> Lines { get; }

    public OrderStatus Status { get; private set; } = OrderStatus.Placed;

    public string? InvoiceId { get; private set; }

    public void MarkInvoiced(string invoiceId)
    {
        Require(OrderStatus.Placed);
        (InvoiceId, Status) = (invoiceId, OrderStatus.Invoiced);
    }

    public void MarkPaid()
    {
        Require(OrderStatus.Invoiced);
        Status = OrderStatus.Paid;
    }

    private void Require(OrderStatus status)
    {
        if (Status != status)
        {
            throw new InvalidOperationException($"order {Id} is {Status}");
        }
    }
}
