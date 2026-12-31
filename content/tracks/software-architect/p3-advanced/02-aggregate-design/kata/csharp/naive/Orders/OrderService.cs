namespace Dojo.Orders;

/// <summary>The application service: load, ask the aggregate, save, publish. No rules of its own.</summary>
public sealed class OrderService(OrderRepository orders, Action<DomainEvent> publish)
{
    public OrderId Create(string orderId, string customerId, string currency)
    {
        var order = new Order(new OrderId(orderId), new CustomerId(customerId), currency);
        Save(order);
        return order.Id;
    }

    public void AddLine(OrderId id, string sku, int quantity, Money unitPrice) =>
        Change(id, order => order.AddLine(sku, quantity, unitPrice));

    public void Submit(OrderId id) => Change(id, order => order.Submit());

    public void Cancel(OrderId id, string reason) => Change(id, order => order.Cancel(reason));

    private void Change(OrderId id, Action<Order> command)
    {
        var order = orders.Find(id) ?? throw new ArgumentException($"unknown order {id.Value}");
        command(order);
        Save(order);
    }

    private void Save(Order order)
    {
        orders.Save(order);
        foreach (var happened in order.PullEvents())
        {
            publish(happened);
        }
    }
}
