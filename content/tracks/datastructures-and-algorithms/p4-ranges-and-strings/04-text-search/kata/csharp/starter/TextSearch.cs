namespace Dojo;

/// <summary>Substring search: the KMP prefix function, overlapping matches, periods and rolling hashes.</summary>
public static class TextSearch
{
    /// <summary>For each prefix of p, the length of its longest proper prefix that is also its suffix.</summary>
    public static int[] PrefixFunction(string p)
    {
        throw new NotImplementedException("todo prefix function");
    }

    /// <summary>Every start of the pattern in the text, overlapping matches included, in order.</summary>
    public static IReadOnlyList<int> FindAll(string text, string pattern)
    {
        throw new NotImplementedException("todo find all");
    }

    /// <summary>The smallest p such that s is its first p characters repeated; 0 for "".</summary>
    public static int SmallestPeriod(string s)
    {
        throw new NotImplementedException("todo smallest period");
    }

    /// <summary>How often each pattern occurs in the text; all patterns have the same, positive length.</summary>
    public static IReadOnlyDictionary<string, int> CountAll(string text, IEnumerable<string> patterns)
    {
        throw new NotImplementedException("todo count all");
    }

    /// <summary>The longest substring that occurs at least twice, the earliest one on ties.</summary>
    public static string LongestRepeated(string s)
    {
        throw new NotImplementedException("todo longest repeated");
    }
}
