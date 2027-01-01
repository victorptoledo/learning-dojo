using Dojo.Legacy;
using Dojo.Shop.Carts;
using Dojo.Shop.Pricing.Api;
using Dojo.Shop.Pricing.Migration;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopGradingTest
{
    private static readonly CartLine[] Cart =
    [
        new("dune", Category.Books, 1299, 10),
        new("cable", Category.Electronics, 899, 3),
        new("tea", Category.Grocery, 450, 2),
    ];

    private static long LegacyTotal(string customer)
    {
        var engine = new PriceEngine();
        return engine.Calc("BK", 1299, 10, customer) + engine.Calc("EL", 899, 3, customer) + engine.Calc("GR", 450, 2, customer);
    }

    [Fact]
    public void CheckoutAsksThePortOncePerLineWithTheCustomerType()
    {
        var pricing = new TenCents();
        var checkout = new Checkout(pricing);
        Assert.Equal(30, checkout.TotalCents(Cart, true));
        PriceRequest[] expected =
        [
            new(Category.Books, 1299, 10, true),
            new(Category.Electronics, 899, 3, true),
            new(Category.Grocery, 450, 2, true),
        ];
        Assert.Equal(expected, pricing.Asked);
        Assert.Equal(0, checkout.TotalCents([], false));
    }

    [Fact]
    public void TheShopPricesExactlyAsBeforeOnLegacy()
    {
        var app = App.Create();
        Assert.All(Enum.GetValues<Category>(), category => Assert.Equal(Mode.Legacy, app.Pricing.ModeOf(category)));
        Assert.Equal(LegacyTotal("G"), app.Checkout.TotalCents(Cart, false));
        Assert.Equal(LegacyTotal("M"), app.Checkout.TotalCents(Cart, true));
    }

    [Fact]
    public void TheShopMigratesEveryCategoryThroughACleanShadowRun()
    {
        var app = App.Create();
        var categories = Enum.GetValues<Category>();
        Array.ForEach(categories, category => app.Pricing.Route(category, Mode.Shadow));
        Array.ForEach([true, false, true], member => app.Checkout.TotalCents(Cart, member));
        Assert.Empty(app.Pricing.Mismatches);
        Array.ForEach(categories, category => app.Pricing.Route(category, Mode.Modern));
        Assert.Equal(LegacyTotal("M"), app.Checkout.TotalCents(Cart, true));
    }

    [Fact]
    public void TheReportStillWorks() => Assert.Equal(1200, App.Create().Report.GuestPriceCents("GR", 450, 2));

    private sealed class TenCents : IPricing
    {
        public List<PriceRequest> Asked { get; } = [];

        public long PriceCents(PriceRequest request)
        {
            Asked.Add(request);
            return 10;
        }
    }
}
