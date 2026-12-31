using Dojo.Store.Shipping.Api;

namespace Dojo.Store.Shipping.Internal;

/// <summary>Picks a carrier by weight.</summary>
public sealed class ShippingService : IShipping
{
    private readonly List<Shipment> shipments = [];

    public Shipment Ship(string orderId, int weightGrams)
    {
        var (carrier, cents) = weightGrams switch
        {
            <= 2_000 => ("letter", 450),
            <= 20_000 => ("parcel", 900),
            _ => ("freight", 4000),
        };
        var shipment = new Shipment(orderId, carrier, cents);
        shipments.Add(shipment);
        return shipment;
    }

    public IReadOnlyList<Shipment> Shipments() => [.. shipments];
}
