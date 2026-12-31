namespace Dojo.Store.Catalog.Api;

/// <summary>What the catalogue publishes.</summary>
public interface ICatalog
{
    ProductView? Product(string sku);
}
