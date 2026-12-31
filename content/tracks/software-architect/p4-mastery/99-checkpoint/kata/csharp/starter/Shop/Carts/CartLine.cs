namespace Dojo.Shop.Carts;

/// <summary>One line of a cart. CategoryCode is a code of the pricing engine.</summary>
public sealed record CartLine(string Sku, string CategoryCode, long UnitPriceCents, int Quantity);
