namespace Dojo;

/// <summary>
/// The orders, in memory. Written for you. Seeded with 30 orders (ids 1 to 30) of customers cust-1
/// to cust-3, in every status, created on 2026-03-01 in a shuffled order.
/// </summary>
public sealed class OrderStore
{
    private static readonly DateTimeOffset SeedDay = new(2026, 3, 1, 0, 0, 0, TimeSpan.Zero);

    private readonly Lock gate = new();
    private readonly SortedDictionary<long, Order> orders = [];

    public OrderStore()
    {
        for (var i = 1; i <= 30; i++)
        {
            orders[i] = new Order(
                i, $"cust-{(i % 3) + 1}", (OrderStatus)(i % 4), 1000 + (i % 5 * 500), SeedDay.AddHours(i * 11 % 30));
        }
    }

    /// <summary>Every order, by id. Filtering, sorting and paging are the API's job.</summary>
    public IReadOnlyList<Order> All()
    {
        lock (gate)
        {
            return [.. orders.Values];
        }
    }

    public Order Find(long id)
    {
        lock (gate)
        {
            return orders.GetValueOrDefault(id) ?? throw new OrderNotFoundException(id);
        }
    }

    public Order Place(string customer, long totalCents)
    {
        lock (gate)
        {
            var id = orders.Count + 1;
            return orders[id] = new Order(id, customer, OrderStatus.Pending, totalCents, DateTimeOffset.UtcNow);
        }
    }

    /// <summary>Cancels a pending or paid order; cancelling a cancelled order changes nothing.</summary>
    public Order Cancel(long id)
    {
        lock (gate)
        {
            var order = Find(id);
            return order.Status == OrderStatus.Shipped
                ? throw new OrderNotCancellableException(id, order.Status)
                : orders[id] = order with { Status = OrderStatus.Cancelled };
        }
    }
}
