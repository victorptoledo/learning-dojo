using Dojo.Legacy;

namespace Dojo.Shop.Carts;

/// <summary>Totals a cart, straight from the legacy engine.</summary>
public sealed class Checkout
{
    private readonly PriceEngine engine = new();

    public long TotalCents(IEnumerable<CartLine> lines, bool member) =>
        lines.Sum(line => engine.Calc(line.CategoryCode, line.UnitPriceCents, line.Quantity, member ? "M" : "G"));
}
