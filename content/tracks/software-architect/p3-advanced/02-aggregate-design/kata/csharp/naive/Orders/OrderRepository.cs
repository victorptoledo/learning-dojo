namespace Dojo.Orders;

/// <summary>One repository per aggregate, keyed by the root's identity.</summary>
public sealed class OrderRepository
{
    private readonly Dictionary<OrderId, Order> orders = [];

    public void Save(Order order) => orders[order.Id] = order;

    public Order? Find(OrderId id) => orders.GetValueOrDefault(id);
}
