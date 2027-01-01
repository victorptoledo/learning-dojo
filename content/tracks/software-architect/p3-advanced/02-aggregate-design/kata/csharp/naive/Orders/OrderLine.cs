namespace Dojo.Orders;

/// <summary>A line inside the order aggregate; only the root creates and replaces them.</summary>
public sealed record OrderLine(string Sku, int Quantity, Money UnitPrice)
{
    public Money Total => UnitPrice * Quantity;
}
