using Dojo.Shop.Pricing.Api;

namespace Dojo.Shop.Carts;

/// <summary>One line of a cart.</summary>
public sealed record CartLine(string Sku, Category Category, long UnitPriceCents, int Quantity);
