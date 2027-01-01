namespace Dojo.Shop.Billing;

/// <summary>An invoice for one order. Do not change it.</summary>
public sealed record Invoice(string Id, string OrderId, string Customer, long NetCents, long VatCents)
{
    public long TotalCents => NetCents + VatCents;
}
