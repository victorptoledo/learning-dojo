using Xunit;

namespace Dojo.Tests;

/// <summary>Each test pins one rule at its boundary.</summary>
public sealed class PricingTest
{
    private static long Total(string? coupon, Tier tier, params Line[] lines) =>
        PricingFactory.Create().Total(lines, coupon, tier);

    [Fact]
    public void ASmallOrderPaysShipping()
    {
        var pricing = PricingFactory.Create();
        Assert.Equal(1_499, pricing.Total([new Line("mug", 1_000, 1)], null, Tier.Standard));
    }

    [Theory]
    [InlineData(2_999, 2_999 + 499)]
    [InlineData(3_000, 3_000)]
    public void ShippingIsAddedBelow3000(long cents, long expected) =>
        Assert.Equal(expected, Total(null, Tier.Standard, new Line("pen", cents, 1)));

    [Theory]
    [InlineData(0)]
    [InlineData(101)]
    public void QuantitiesOutside1To100AreRefused(int quantity) =>
        Assert.Throws<ArgumentException>(() => Total(null, Tier.Standard, new Line("pen", 100, quantity)));

    [Fact]
    public void AQuantityOf100IsFine() =>
        Assert.Equal(9_000, Total(null, Tier.Standard, new Line("pen", 100, 100)));

    [Fact]
    public void AnEmptyCartIsRefused() =>
        Assert.Throws<ArgumentException>(() => Total(null, Tier.Standard));

    [Theory]
    [InlineData(9)]
    [InlineData(10)]
    public void TenUnitsGetTheBulkDiscountAndNineDoNot(int quantity) =>
        Assert.Equal(9_000, Total(null, Tier.Standard, new Line("mug", 1_000, quantity)));

    /// <summary>10 x 15 = 150, 10 % off = 135 (per unit: 13 x 10 = 130), plus shipping.</summary>
    [Fact]
    public void TheBulkDiscountRoundsTheLineAndNotEachUnit() =>
        Assert.Equal(135 + 499, Total(null, Tier.Standard, new Line("clip", 15, 10)));

    [Theory]
    [InlineData(4_999, 4_999)]
    [InlineData(5_000, 4_500)]
    public void TheCouponNeedsASubtotalOfAtLeast5000(long cents, long expected) =>
        Assert.Equal(expected, Total("SAVE5", Tier.Standard, new Line("lamp", cents, 1)));

    [Fact]
    public void UnknownCouponsAreRefused() =>
        Assert.Throws<ArgumentException>(() => Total("FREE", Tier.Standard, new Line("lamp", 5_000, 1)));

    /// <summary>5 200 - 500 = 4 700, then 5 % off. Gold first would give 4 940 and no coupon.</summary>
    [Fact]
    public void GoldComesAfterTheCoupon() =>
        Assert.Equal(4_465, Total("SAVE5", Tier.Gold, new Line("lamp", 5_200, 1)));

    /// <summary>3 010 x 0.95 = 2 859.5, so 2 859: below 3 000, and shipping is added.</summary>
    [Fact]
    public void GoldRoundsDown() =>
        Assert.Equal(2_859 + 499, Total(null, Tier.Gold, new Line("lamp", 3_010, 1)));
}
