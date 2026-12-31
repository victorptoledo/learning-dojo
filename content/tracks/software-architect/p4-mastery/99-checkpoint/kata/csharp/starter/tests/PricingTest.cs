using Dojo.Legacy;
using Dojo.Shop.Pricing.Api;
using Dojo.Shop.Pricing.Legacy;
using Dojo.Shop.Pricing.Migration;
using Dojo.Shop.Pricing.Modern;
using Xunit;

namespace Dojo.Tests;

public class PricingTest
{
    private readonly LegacyPricing legacy = new(new PriceEngine());

    [Theory]
    [InlineData(1)]
    [InlineData(3)]
    [InlineData(10)]
    public void ModernAgreesWithLegacyOnAFewLines(int quantity)
    {
        foreach (var category in Enum.GetValues<Category>())
        {
            var request = new PriceRequest(category, 333, quantity, true);
            Assert.Equal(legacy.PriceCents(request), new ModernPricing().PriceCents(request));
        }
    }

    [Fact]
    public void AShadowRunAnswersWithLegacyAndLogsDifferences()
    {
        var pricing = new StranglerPricing(legacy, new OneCent());
        pricing.Route(Category.Books, Mode.Shadow);
        Assert.Equal(1000, pricing.PriceCents(new PriceRequest(Category.Books, 1000, 1, false)));
        Assert.Equal([1000L], pricing.Mismatches.Select(mismatch => mismatch.LegacyCents));
    }

    /// <summary>A wrong implementation of the port.</summary>
    private sealed class OneCent : IPricing
    {
        public long PriceCents(PriceRequest request) => 1;
    }
}
