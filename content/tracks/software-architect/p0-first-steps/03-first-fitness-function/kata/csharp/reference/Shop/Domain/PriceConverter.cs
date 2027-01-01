namespace Dojo.Shop.Domain;

/// <summary>Converts prices to euros, which is what the accounts are kept in.</summary>
public sealed class PriceConverter(IExchangeRates rates)
{
    public long ToEuroCents(long cents, string currency)
    {
        if (currency == "EUR")
        {
            return cents;
        }

        return (long)decimal.Round(cents * rates.ToEuro(currency), MidpointRounding.ToEven);
    }
}
