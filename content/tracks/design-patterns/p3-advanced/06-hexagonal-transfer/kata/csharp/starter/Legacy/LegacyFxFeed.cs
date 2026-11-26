namespace Dojo.Legacy;

/// <summary>
/// The treasury department's rate feed, written in 2009. You cannot change it. Ask for a pair
/// such as "EURUSD" and it answers "EURUSD=1.0842", or "N/A" when it has no quote for that
/// pair. It only knows each pair in one direction.
/// </summary>
public class LegacyFxFeed
{
    private static readonly Dictionary<string, string> Quotes = new()
    {
        ["EURUSD"] = "1.0842",
        ["GBPEUR"] = "1.1650",
        ["USDJPY"] = "151.20",
    };

    public string Quote(string pair) => Quotes.TryGetValue(pair, out var rate) ? $"{pair}={rate}" : "N/A";
}
