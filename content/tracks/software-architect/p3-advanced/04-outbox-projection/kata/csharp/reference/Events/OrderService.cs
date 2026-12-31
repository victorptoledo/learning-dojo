namespace Dojo.Events;

/// <summary>Places and cancels orders, writing each change and its event in one transaction.</summary>
public sealed class OrderService(Database db)
{
    public void Place(string orderId, string customerId, long amountCents)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(amountCents, 1);
        db.InTransaction(tx =>
        {
            if (!tx.Orders.TryAdd(orderId, new OrderRow(orderId, customerId, amountCents, OrderStatus.Placed)))
            {
                throw new ArgumentException($"duplicate order {orderId}");
            }

            tx.Outbox.Add(new OutboxMessage(
                new Event($"evt-{orderId}-placed", EventType.OrderPlaced, orderId, customerId, amountCents)));
        });
    }

    public void Cancel(string orderId) => db.InTransaction(tx =>
    {
        var row = tx.Orders.GetValueOrDefault(orderId) ?? throw new ArgumentException($"unknown order {orderId}");
        if (row.Status == OrderStatus.Cancelled)
        {
            throw new InvalidOperationException($"order already cancelled {orderId}");
        }

        tx.Orders[orderId] = row with { Status = OrderStatus.Cancelled };
        tx.Outbox.Add(new OutboxMessage(new Event(
            $"evt-{orderId}-cancelled", EventType.OrderCancelled, orderId, row.CustomerId, row.AmountCents)));
    });
}
