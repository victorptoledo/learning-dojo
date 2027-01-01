namespace Dojo.Shop.Sales;

/// <summary>A product as sales sees it: something with a name and a price.</summary>
public sealed record Product(string Sku, string Name, long PriceCents, bool Discontinued)
{
    public static Product Of(Catalog.Product old) => new(old.Sku, old.Name, old.PriceCents, old.Discontinued);
}
