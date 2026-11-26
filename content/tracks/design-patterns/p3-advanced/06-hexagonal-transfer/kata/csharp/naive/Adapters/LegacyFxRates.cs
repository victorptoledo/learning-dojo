using System.Globalization;
using Dojo.Domain;
using Dojo.Legacy;

namespace Dojo.Adapters;

/// <summary>
/// Anti-corruption layer: turns the 2009 feed's "EURUSD=1.0842" strings and "N/A" answers into
/// the domain's decimal rates and exceptions, and inverts pairs the feed knows only one way.
/// </summary>
public sealed class LegacyFxRates(LegacyFxFeed feed) : IExchangeRates
{
    public decimal Rate(string from, string to)
    {
        if (Parse(feed.Quote(from + to)) is { } direct)
        {
            return direct;
        }
        if (Parse(feed.Quote(to + from)) is { } inverse)
        {
            return Math.Round(1m / inverse, 6, MidpointRounding.ToEven);
        }
        throw new RateUnavailableException($"{from} to {to}");
    }

    private static decimal? Parse(string answer)
    {
        var equals = answer.IndexOf('=');
        return equals < 0 ? null : decimal.Parse(answer[(equals + 1)..], CultureInfo.InvariantCulture);
    }
}
