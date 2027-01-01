namespace Dojo;

/// <summary>Creates one shipment per order, however often its event arrives.</summary>
public sealed class ShippingConsumer(Database db)
{
    private readonly Database db = db;

    /// <summary>True when the event was processed now, false when there was nothing to do.</summary>
    public Task<bool> HandleAsync(string eventId, string type, string payload) =>
        throw new NotImplementedException("todo insert the processed event and the shipment in one transaction");
}
