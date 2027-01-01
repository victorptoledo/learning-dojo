using Dojo.Legacy;
using Dojo.Shop.Pricing.Api;
using Dojo.Shop.Pricing.Legacy;
using Dojo.Shop.Pricing.Modern;
using Xunit;

namespace Dojo.Tests;

public class PricingGradingTest
{
    private static readonly long[] Units = [0, 1, 7, 99, 333, 999, 1000, 1001, 4999, 12345];
    private static readonly int[] Quantities = [1, 2, 3, 4, 9, 10, 11, 25];

    private readonly PriceEngine engine = new();

    private void AssertAgreesWithTheEngine(IPricing pricing)
    {
        var lines =
            from category in new[] { (Category.Books, "BK"), (Category.Electronics, "EL"), (Category.Grocery, "GR") }
            from unit in Units
            from quantity in Quantities
            from member in new[] { false, true }
            select (new PriceRequest(category.Item1, unit, quantity, member), category.Item2);
        foreach (var (request, code) in lines)
        {
            var expected = engine.Calc(code, request.UnitPriceCents, request.Quantity, request.Member ? "M" : "G");
            var actual = pricing.PriceCents(request);
            Assert.True(expected == actual, $"{request} costs {expected}, not {actual}");
        }
    }

    [Fact]
    public void TheLegacyAdapterTranslatesEveryCategoryAndCustomer() =>
        AssertAgreesWithTheEngine(new LegacyPricing(engine));

    [Fact]
    public void TheModernPricingGivesTheSamePriceAsTheEngineToTheCent() =>
        AssertAgreesWithTheEngine(new ModernPricing());

    [Theory]
    [InlineData(Category.Books, 1000, 10, false, 9000)]
    [InlineData(Category.Books, 950, 10, true, 8122)]
    [InlineData(Category.Electronics, 333, 3, false, 969 + 450)]
    [InlineData(Category.Grocery, 999, 1, true, 1169)]
    [InlineData(Category.Grocery, 1000, 1, false, 1000)]
    public void SomeKnownPrices(Category category, long unit, int quantity, bool member, long expected) =>
        Assert.Equal(expected, new ModernPricing().PriceCents(new PriceRequest(category, unit, quantity, member)));

    [Theory]
    [InlineData(100, 0)]
    [InlineData(-1, 1)]
    public void TheModernPricingRefusesBadLinesLikeTheEngine(long unit, int quantity) =>
        Assert.ThrowsAny<ArgumentException>(
            () => new ModernPricing().PriceCents(new PriceRequest(Category.Grocery, unit, quantity, false)));
}
