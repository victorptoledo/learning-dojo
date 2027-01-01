using Dojo.Shop.Application;
using Dojo.Shop.Domain;
using Dojo.Shop.Infra;

namespace Dojo.Shop;

/// <summary>The composition root: the one place that knows every namespace and wires them together.</summary>
public static class App
{
    public static PlaceOrder PlaceOrder(OrderTable table) =>
        new(table, new PriceConverter(new FxApiRates(new FxApiClient())));
}
