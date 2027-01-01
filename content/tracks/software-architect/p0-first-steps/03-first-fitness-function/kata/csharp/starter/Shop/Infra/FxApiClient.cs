namespace Dojo.Shop.Infra;

/// <summary>Stands in for a currency HTTP API: in production it needs a network and a key. Do not change it.</summary>
public sealed class FxApiClient
{
    private static readonly Dictionary<string, decimal> Quotes = new()
    {
        ["USDEUR"] = 0.92m,
        ["GBPEUR"] = 1.17m,
        ["BRLEUR"] = 0.17m,
    };

    /// <summary>The price of one unit of the first currency in the second, for a pair such as "USDEUR".</summary>
    public decimal Quote(string pair) =>
        Quotes.TryGetValue(pair, out var rate) ? rate : throw new ArgumentException($"no quote for {pair}");
}
