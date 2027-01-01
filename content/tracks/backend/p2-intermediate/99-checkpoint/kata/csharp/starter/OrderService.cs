namespace Dojo;

/// <summary>Places orders and writes their events.</summary>
public sealed class OrderService(Database db)
{
    private readonly Database db = db;

    /// <summary>Saves the order and its OrderPlaced event together, or neither.</summary>
    public Task<Order> PlaceAsync(string customer, long totalCents) =>
        throw new NotImplementedException("todo insert the order and its event in one transaction");
}
