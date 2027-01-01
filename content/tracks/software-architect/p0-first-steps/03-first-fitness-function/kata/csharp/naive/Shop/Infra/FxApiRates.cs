using Dojo.Shop.Domain;

namespace Dojo.Shop.Infra;

/// <summary>The adapter: the domain's port, implemented with the currency API.</summary>
public sealed class FxApiRates(FxApiClient client) : IExchangeRates
{
    public decimal ToEuro(string currency) => client.Quote(currency + "EUR");
}
