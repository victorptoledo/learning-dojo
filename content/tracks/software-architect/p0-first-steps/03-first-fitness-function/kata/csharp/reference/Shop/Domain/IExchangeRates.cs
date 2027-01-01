namespace Dojo.Shop.Domain;

/// <summary>A port: what the domain needs to know about currencies, in its own words.</summary>
public interface IExchangeRates
{
    /// <summary>How many euros one unit of <paramref name="currency"/> is worth.</summary>
    decimal ToEuro(string currency);
}
