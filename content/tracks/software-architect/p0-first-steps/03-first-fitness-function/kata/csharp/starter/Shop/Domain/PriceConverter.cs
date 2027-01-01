using Dojo.Shop.Infra;

namespace Dojo.Shop.Domain;

/// <summary>Converts prices to euros, which is what the accounts are kept in.</summary>
public sealed class PriceConverter
{
    private readonly FxApiClient client = new();

    public long ToEuroCents(long cents, string currency)
    {
        if (currency == "EUR")
        {
            return cents;
        }

        return (long)decimal.Round(cents * client.Quote(currency + "EUR"), MidpointRounding.ToEven);
    }
}
