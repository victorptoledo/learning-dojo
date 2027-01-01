using Xunit;

namespace Dojo.Tests;

/// <summary>Your tests. Get the implementation from PricingFactory.Create() in every test.</summary>
public sealed class PricingTest
{
    [Fact]
    public void ASmallOrderPaysShipping()
    {
        var pricing = PricingFactory.Create();
        Assert.Equal(1_499, pricing.Total([new Line("mug", 1_000, 1)], null, Tier.Standard));
    }
}
