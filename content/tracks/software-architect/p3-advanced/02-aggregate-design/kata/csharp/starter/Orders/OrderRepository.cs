namespace Dojo.Orders;

public sealed class OrderRepository
{
    private readonly Dictionary<string, Order> orders = [];

    public void Save(Order order) => orders[order.Id] = order;

    public Order? Find(string id) => orders.GetValueOrDefault(id);
}
