namespace Dojo.Orders;

/// <summary>Where the rules live today: some of them, in some methods.</summary>
public sealed class OrderService(OrderRepository orders, Action<string> publish)
{
    public void AddLine(string orderId, string sku, int quantity, long unitPriceCents)
    {
        var order = Load(orderId);
        if (order.Status != "Draft")
        {
            throw new InvalidOperationException($"order is {order.Status}");
        }

        order.TotalCents += quantity * unitPriceCents;
        if (order.Lines.Find(line => line.Sku == sku) is { } known)
        {
            known.Quantity += quantity;
        }
        else
        {
            order.Lines.Add(new OrderLine(sku, quantity, unitPriceCents));
        }
    }

    public void RemoveLine(string orderId, string sku) => Load(orderId).Lines.RemoveAll(line => line.Sku == sku);

    public void Submit(string orderId)
    {
        var order = Load(orderId);
        order.Status = "Submitted";
        publish($"submitted {orderId} for {order.Customer.Name}");
    }

    private Order Load(string id) => orders.Find(id) ?? throw new ArgumentException($"unknown order {id}");
}
