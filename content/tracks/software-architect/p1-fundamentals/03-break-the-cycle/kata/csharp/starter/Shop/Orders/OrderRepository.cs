namespace Dojo.Shop.Orders;

/// <summary>An in-memory store of orders.</summary>
public sealed class OrderRepository
{
    private readonly Dictionary<string, Order> orders = [];

    public void Save(Order order) => orders[order.Id] = order;

    public bool Contains(string id) => orders.ContainsKey(id);

    public Order Get(string id) =>
        orders.TryGetValue(id, out var order) ? order : throw new ArgumentException($"unknown order {id}");
}
