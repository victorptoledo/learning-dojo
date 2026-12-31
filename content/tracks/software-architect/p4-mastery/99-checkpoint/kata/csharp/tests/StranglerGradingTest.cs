using Dojo.Shop.Pricing.Api;
using Dojo.Shop.Pricing.Migration;
using Xunit;

namespace Dojo.Tests;

public class StranglerGradingTest
{
    private readonly Fake legacy = new(request => request.UnitPriceCents * request.Quantity);
    private readonly Fake modern = new(request => request.UnitPriceCents * request.Quantity);
    private readonly StranglerPricing pricing;

    public StranglerGradingTest() => pricing = new StranglerPricing(legacy, modern);

    private static PriceRequest One(long unit, Category category = Category.Books) => new(category, unit, 1, false);

    private static void Ask(StranglerPricing pricing, int from, int count, Category category = Category.Books)
    {
        foreach (var unit in Enumerable.Range(from, count))
        {
            pricing.PriceCents(One(unit, category));
        }
    }

    private static void AssertNoCutOver(StranglerPricing pricing)
    {
        var refusal = Assert.Throws<InvalidOperationException>(() => pricing.Route(Category.Books, Mode.Modern));
        Assert.Equal("Books needs a clean shadow run first", refusal.Message);
    }

    [Fact]
    public void EveryCategoryStartsOnLegacyAndModernIsNeverAsked()
    {
        Assert.All(Enum.GetValues<Category>(), category => Assert.Equal(Mode.Legacy, pricing.ModeOf(category)));
        Assert.Equal(500, pricing.PriceCents(One(500)));
        Assert.Single(legacy.Asked);
        Assert.Empty(modern.Asked);
    }

    [Fact]
    public void AShadowRunAsksBothAndAnswersWithLegacy()
    {
        var wrong = new Fake(_ => 1);
        var shadowed = new StranglerPricing(legacy, wrong);
        shadowed.Route(Category.Books, Mode.Shadow);
        Assert.Equal(700, shadowed.PriceCents(One(700)));
        Assert.Equal([One(700)], wrong.Asked);
        Assert.Equal([new Mismatch(One(700), 700, "1")], shadowed.Mismatches);
    }

    [Fact]
    public void AMatchingShadowRunLogsNothing()
    {
        pricing.Route(Category.Books, Mode.Shadow);
        Assert.Equal(700, pricing.PriceCents(One(700)));
        Assert.Empty(pricing.Mismatches);
        Assert.Single(modern.Asked);
    }

    [Fact]
    public void AFailingModernNeverFailsTheCustomer()
    {
        var shadowed = new StranglerPricing(legacy, new Fake(_ => throw new KeyNotFoundException("rule missing")));
        shadowed.Route(Category.Grocery, Mode.Shadow);
        Assert.Equal(500, shadowed.PriceCents(One(500, Category.Grocery)));
        Assert.Equal([new Mismatch(One(500, Category.Grocery), 500, "error: rule missing")], shadowed.Mismatches);
    }

    [Fact]
    public void AFailingLegacyStillFailsAndModernIsNotAsked()
    {
        var shadowed = new StranglerPricing(new Fake(_ => throw new ArgumentException("bad line")), modern);
        shadowed.Route(Category.Books, Mode.Shadow);
        Assert.Throws<ArgumentException>(() => shadowed.PriceCents(One(1)));
        Assert.Empty(modern.Asked);
        Assert.Empty(shadowed.Mismatches);
    }

    [Fact]
    public void RoutesArePerCategory()
    {
        pricing.Route(Category.Electronics, Mode.Shadow);
        pricing.PriceCents(One(10));
        Assert.Empty(modern.Asked);
        Assert.Equal(Mode.Legacy, pricing.ModeOf(Category.Books));
        Assert.Equal(Mode.Shadow, pricing.ModeOf(Category.Electronics));
    }

    [Fact]
    public void CuttingOverNeedsThreeCleanComparisons()
    {
        AssertNoCutOver(pricing);
        pricing.Route(Category.Books, Mode.Shadow);
        Ask(pricing, 100, 2);
        AssertNoCutOver(pricing);
        Assert.Equal(Mode.Shadow, pricing.ModeOf(Category.Books));
        Ask(pricing, 102, 1);
        pricing.Route(Category.Books, Mode.Modern);
        Assert.Equal(Mode.Modern, pricing.ModeOf(Category.Books));
    }

    [Fact]
    public void TheComparisonsOfOtherCategoriesDoNotCount()
    {
        pricing.Route(Category.Books, Mode.Shadow);
        pricing.Route(Category.Grocery, Mode.Shadow);
        Ask(pricing, 100, 5, Category.Grocery);
        AssertNoCutOver(pricing);
    }

    [Fact]
    public void AMismatchBlocksTheCutOverUntilANewShadowRun()
    {
        var flaky = new Fake(request => request.UnitPriceCents == 101 ? 0 : request.UnitPriceCents);
        var shadowed = new StranglerPricing(legacy, flaky);
        shadowed.Route(Category.Books, Mode.Shadow);
        Ask(shadowed, 100, 6);
        AssertNoCutOver(shadowed);

        // Staying in shadow does not forget the mismatch.
        shadowed.Route(Category.Books, Mode.Shadow);
        Ask(shadowed, 102, 3);
        AssertNoCutOver(shadowed);

        shadowed.Route(Category.Books, Mode.Legacy);
        shadowed.Route(Category.Books, Mode.Shadow);
        Ask(shadowed, 102, 3);
        shadowed.Route(Category.Books, Mode.Modern);
        Assert.Single(shadowed.Mismatches);
    }

    [Fact]
    public void AfterTheCutOverOnlyModernAnswersAndRollbackIsAlwaysAllowed()
    {
        pricing.Route(Category.Books, Mode.Shadow);
        Ask(pricing, 100, 3);
        pricing.Route(Category.Books, Mode.Modern);
        Assert.Equal(42, pricing.PriceCents(One(42)));
        Assert.Equal(3, legacy.Asked.Count);
        pricing.Route(Category.Books, Mode.Legacy);
        Assert.Equal(Mode.Legacy, pricing.ModeOf(Category.Books));
        AssertNoCutOver(pricing);
    }

    [Fact]
    public void TheMismatchLogCannotBeChangedFromOutside()
    {
        var shadowed = new StranglerPricing(legacy, new Fake(_ => 1));
        shadowed.Route(Category.Books, Mode.Shadow);
        shadowed.PriceCents(One(5));
        if (shadowed.Mismatches is IList<Mismatch> { IsReadOnly: false } log)
        {
            log.Clear();
        }

        Assert.Single(shadowed.Mismatches);
    }

    /// <summary>A pricing that remembers what it was asked.</summary>
    private sealed class Fake(Func<PriceRequest, long> answer) : IPricing
    {
        public List<PriceRequest> Asked { get; } = [];

        public long PriceCents(PriceRequest request)
        {
            Asked.Add(request);
            return answer(request);
        }
    }
}
