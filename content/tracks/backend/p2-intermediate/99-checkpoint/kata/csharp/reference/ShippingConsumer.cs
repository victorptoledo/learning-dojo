using System.Text.Json;

namespace Dojo;

/// <summary>Creates one shipment per order, however often its event arrives.</summary>
public sealed class ShippingConsumer(Database db)
{
    /// <summary>True when the event was processed now, false when there was nothing to do.</summary>
    public async Task<bool> HandleAsync(string eventId, string type, string payload)
    {
        if (type != "OrderPlaced")
        {
            return false;
        }

        using var json = JsonDocument.Parse(payload);
        var orderId = json.RootElement.GetProperty("orderId").GetInt64();
        try
        {
            return await db.TransactionAsync(tables =>
            {
                tables.InsertProcessed(eventId);
                tables.InsertShipment(orderId);
                return true;
            });
        }
        catch (DuplicateEventException)
        {
            return false;
        }
    }
}
