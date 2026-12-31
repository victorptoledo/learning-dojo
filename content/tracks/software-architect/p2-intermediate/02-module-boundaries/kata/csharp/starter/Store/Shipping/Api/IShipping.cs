namespace Dojo.Store.Shipping.Api;

public sealed record Shipment(string OrderId, string Carrier, long CostCents);

/// <summary>What shipping publishes.</summary>
public interface IShipping
{
    IReadOnlyList<Shipment> Shipments();
}
