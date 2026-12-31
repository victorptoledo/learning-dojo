using Dojo.Shop.Infra;

namespace Dojo.Shop.Domain;

/// <summary>Converts prices to euros, which is what the accounts are kept in.</summary>
public sealed class PriceConverter(IExchangeRates? rates = null)
{
    private readonly IExchangeRates rates = rates ?? new FxApiRates(new FxApiClient());

    public long ToEuroCents(long cents, string currency) =>
        currency == "EUR"
            ? cents
            : (long)decimal.Round(cents * rates.ToEuro(currency), MidpointRounding.ToEven);
}
