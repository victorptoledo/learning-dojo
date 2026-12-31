namespace Dojo.Shop.Catalog;

/// <summary>The legacy product: one class for everybody. After the split it is only an import format.</summary>
public sealed class Product
{
    public required string Sku { get; init; }
    public required string Name { get; set; }
    public required string Description { get; set; }
    public required long PriceCents { get; set; }
    public bool Discontinued { get; set; }
    public required int WeightGrams { get; set; }
    public required string BinLocation { get; set; }
    public required int StockOnHand { get; set; }
}
