using Dojo.Shop.Application;
using Dojo.Shop.Domain;
using Dojo.Shop.Infra;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopGradingTest
{
    /// <summary>Fake rates: always the same answer, and a list of what was asked.</summary>
    private sealed class FixedRate(decimal rate) : IExchangeRates
    {
        public List<string> Asked { get; } = [];

        public decimal ToEuro(string currency)
        {
            Asked.Add(currency);
            return rate;
        }
    }

    [Fact]
    public void Structure_TheDomainUsesNothingFromApplicationOrInfra()
    {
        var shop = GradingGraph.Scan("Dojo.Shop");
        Assert.True(shop.ContainsKey("Dojo.Shop.Domain.PriceConverter"), "the scan found no shop types");
        var bad =
            from entry in shop
            where entry.Key.StartsWith("Dojo.Shop.Domain.")
            from used in entry.Value
            where used.StartsWith("Dojo.Shop.Infra.") || used.StartsWith("Dojo.Shop.Application.")
            select $"{entry.Key} -> {used}";
        Assert.Empty(bad);
    }

    [Fact]
    public void Structure_ExchangeRatesIsAPortInTheDomain()
    {
        Assert.True(typeof(IExchangeRates).IsInterface, "IExchangeRates should be an interface");
        Assert.True(typeof(IExchangeRates).IsAssignableFrom(typeof(FxApiRates)), "FxApiRates should implement it");
    }

    [Fact]
    public void ConvertsWithTheRatesItIsGiven()
    {
        var rates = new FixedRate(1.5m);
        Assert.Equal(1500, new PriceConverter(rates).ToEuroCents(1000, "CHF"));
        Assert.Equal(["CHF"], rates.Asked);
    }

    [Fact]
    public void RoundsHalfEvenToWholeCents()
    {
        var converter = new PriceConverter(new FixedRate(0.17m));
        Assert.Equal(42, converter.ToEuroCents(250, "BRL"));
        Assert.Equal(26, converter.ToEuroCents(150, "BRL"));
    }

    [Fact]
    public void EuroIsNeverLookedUp()
    {
        var rates = new FixedRate(2);
        Assert.Equal(999, new PriceConverter(rates).ToEuroCents(999, "EUR"));
        Assert.Empty(rates.Asked);
    }

    [Fact]
    public void TheAdapterAsksTheClientForThePairToEuro()
    {
        var rates = new FxApiRates(new FxApiClient());
        Assert.Equal(1.17m, rates.ToEuro("GBP"));
        Assert.ThrowsAny<ArgumentException>(() => rates.ToEuro("JPY"));
    }

    [Fact]
    public void PlaceOrderStoresTheRowAndReturnsEuros()
    {
        var table = new OrderTable();
        var useCase = new PlaceOrder(table, new PriceConverter(new FixedRate(2)));
        var order = new Order("o-7", "USD", new OrderLine("pen", 3, 150), new OrderLine("ink", 1, 400));
        Assert.Equal(1700, useCase.Place(order));
        Assert.Equal([new OrderRow("o-7", 2, 1700)], table.All());
    }

    [Fact]
    public void TheAppWiresTheRealClient()
    {
        var table = new OrderTable();
        Assert.Equal(1170, App.PlaceOrder(table).Place(new Order("o-8", "GBP", new OrderLine("map", 1, 1000))));
        Assert.Equal(1170, table.Find("o-8")?.TotalEuroCents);
    }
}
