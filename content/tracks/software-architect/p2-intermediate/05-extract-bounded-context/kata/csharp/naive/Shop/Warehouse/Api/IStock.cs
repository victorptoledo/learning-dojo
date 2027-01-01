namespace Dojo.Shop.Warehouse.Api;

/// <summary>What the warehouse publishes for its customers.</summary>
public interface IStock
{
    /// <summary>Takes the quantity off the shelf, or returns false and changes nothing.</summary>
    bool Reserve(string sku, int quantity);
}
