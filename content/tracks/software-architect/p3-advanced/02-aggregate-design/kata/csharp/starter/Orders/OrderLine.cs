namespace Dojo.Orders;

public sealed class OrderLine(string sku, int quantity, long unitPriceCents)
{
    public string Sku { get; } = sku;

    public int Quantity { get; set; } = quantity;

    public long UnitPriceCents { get; } = unitPriceCents;
}
