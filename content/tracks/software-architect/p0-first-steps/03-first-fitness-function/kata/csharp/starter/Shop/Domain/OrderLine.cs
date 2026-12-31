namespace Dojo.Shop.Domain;

/// <summary>One product in an order.</summary>
public sealed record OrderLine
{
    public OrderLine(string sku, int quantity, long unitPriceCents)
    {
        if (quantity <= 0 || unitPriceCents < 0)
        {
            throw new ArgumentException($"bad line for {sku}");
        }

        (Sku, Quantity, UnitPriceCents) = (sku, quantity, unitPriceCents);
    }

    public string Sku { get; }

    public int Quantity { get; }

    public long UnitPriceCents { get; }

    public long TotalCents => Quantity * UnitPriceCents;
}
