using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's prices, so they pass before and after the
/// refactoring. Keep them green while you move the code.
/// </summary>
public class ShippingCalculatorTests
{
    private readonly ShippingCalculator calculator = new();

    [Fact]
    public void Standard_adds_per_started_kilo_above_two_and_abroad()
    {
        Assert.Equal(499, calculator.QuoteCents("standard", new Parcel(1500, "PT")));
        Assert.Equal(499 + 2 * 150 + 700, calculator.QuoteCents("standard", new Parcel(3200, "ES")));
    }

    [Fact]
    public void Express_doubles_abroad_and_fragile_costs_extra()
    {
        Assert.Equal(1299 + 2 * 250 + 300, calculator.QuoteCents("express", new Parcel(1200, "PT", true)));
        Assert.Equal((1299 + 250) * 2, calculator.QuoteCents("express", new Parcel(800, "FR")));
    }

    [Fact]
    public void Pickup_and_freight_have_limits()
    {
        Assert.Equal(199, calculator.QuoteCents("pickup", new Parcel(9000, "PT", true)));
        Assert.Throws<ArgumentException>(() => calculator.QuoteCents("pickup", new Parcel(12_000, "PT")));
        Assert.Equal(4500 + 31 * 80, calculator.QuoteCents("freight", new Parcel(30_500, "DE")));
    }

    [Fact]
    public void Unknown_methods_are_refused()
    {
        var error = Assert.Throws<ArgumentException>(() => calculator.QuoteCents("teleport", new Parcel(100, "PT")));
        Assert.Equal("unknown shipping method: teleport", error.Message);
    }
}
