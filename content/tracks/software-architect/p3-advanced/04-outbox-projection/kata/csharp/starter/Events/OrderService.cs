namespace Dojo.Events;

/// <summary>Places and cancels orders. Today it writes to two systems and hopes.</summary>
public sealed class OrderService(Database db, IBroker broker)
{
    public void Place(string orderId, string customerId, long amountCents) => db.InTransaction(tx =>
    {
        if (!tx.Orders.TryAdd(orderId, new OrderRow(orderId, customerId, amountCents, OrderStatus.Placed)))
        {
            throw new ArgumentException($"duplicate order {orderId}");
        }

        broker.Publish(new Event($"evt-{orderId}-placed", EventType.OrderPlaced, orderId, customerId, amountCents));
        ArgumentOutOfRangeException.ThrowIfLessThan(amountCents, 1);
    });

    public void Cancel(string orderId)
    {
        var row = db.Orders.GetValueOrDefault(orderId) ?? throw new ArgumentException($"unknown order {orderId}");
        db.InTransaction(tx => tx.Orders[orderId] = row with { Status = OrderStatus.Cancelled });
        broker.Publish(new Event(
            $"evt-{orderId}-cancelled", EventType.OrderCancelled, orderId, row.CustomerId, row.AmountCents));
    }
}
