using Dojo.Legacy;
using Dojo.Shop.Carts;
using Dojo.Shop.Pricing.Legacy;
using Dojo.Shop.Pricing.Migration;
using Dojo.Shop.Pricing.Modern;
using Dojo.Shop.Reports;

namespace Dojo.Shop;

/// <summary>The composition root: the one place that knows every implementation.</summary>
public sealed record App(Checkout Checkout, StranglerPricing Pricing, SalesReport Report)
{
    public static App Create()
    {
        var pricing = new StranglerPricing(new LegacyPricing(new PriceEngine()), new ModernPricing());
        return new App(new Checkout(pricing), pricing, new SalesReport());
    }
}
