using Dojo.Shop.Carts;
using Dojo.Shop.Reports;

namespace Dojo.Shop;

/// <summary>The composition root: the one place that knows every implementation.</summary>
public sealed record App(Checkout Checkout, SalesReport Report)
{
    public static App Create() => new(new Checkout(), new SalesReport());
}
