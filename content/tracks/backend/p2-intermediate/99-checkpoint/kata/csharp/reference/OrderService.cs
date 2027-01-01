using System.Text.Json;

namespace Dojo;

/// <summary>Places orders and writes their events.</summary>
public sealed class OrderService(Database db)
{
    /// <summary>Saves the order and its OrderPlaced event together, or neither.</summary>
    public Task<Order> PlaceAsync(string customer, long totalCents) =>
        db.TransactionAsync(tables =>
        {
            var order = tables.InsertOrder(customer, totalCents);
            var payload = new OrderPlaced(order.Id, order.Customer, order.TotalCents);
            tables.InsertEvent(nameof(OrderPlaced), JsonSerializer.Serialize(payload, JsonSerializerOptions.Web));
            return customer == "blocked" ? throw new OrderRefusedException(customer) : order;
        });

    private sealed record OrderPlaced(long OrderId, string Customer, long TotalCents);
}
