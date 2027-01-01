namespace Dojo;

/// <summary>Substring search: the KMP prefix function, overlapping matches, periods and rolling hashes.</summary>
public static class TextSearch
{
    private const ulong Mod = (1UL << 61) - 1;
    private static readonly ulong Base = (ulong)Random.Shared.NextInt64(1 << 20, 1L << 60); // no prepared collisions

    /// <summary>For each prefix of p, the length of its longest proper prefix that is also its suffix.</summary>
    public static int[] PrefixFunction(string p)
    {
        ArgumentNullException.ThrowIfNull(p);
        var pi = new int[p.Length];
        for (int i = 1, k = 0; i < p.Length; i++)
        {
            while (k > 0 && p[i] != p[k])
            {
                k = pi[k - 1];
            }
            if (p[i] == p[k])
            {
                k++;
            }
            pi[i] = k;
        }
        return pi;
    }

    /// <summary>Every start of the pattern in the text, overlapping matches included, in order.</summary>
    public static IReadOnlyList<int> FindAll(string text, string pattern)
    {
        ArgumentNullException.ThrowIfNull(text);
        ArgumentException.ThrowIfNullOrEmpty(pattern);
        var pi = PrefixFunction(pattern);
        var starts = new List<int>();
        for (int i = 0, k = 0; i < text.Length; i++)
        {
            while (k > 0 && text[i] != pattern[k])
            {
                k = pi[k - 1];
            }
            if (text[i] == pattern[k])
            {
                k++;
            }
            if (k == pattern.Length)
            {
                starts.Add(i - k + 1);
                k = pi[k - 1];
            }
        }
        return starts;
    }

    /// <summary>The smallest p such that s is its first p characters repeated; 0 for "".</summary>
    public static int SmallestPeriod(string s)
    {
        ArgumentNullException.ThrowIfNull(s);
        if (s == "")
        {
            return 0;
        }
        var period = s.Length - PrefixFunction(s)[^1];
        return s.Length % period == 0 ? period : s.Length;
    }

    /// <summary>How often each pattern occurs in the text; all patterns have the same, positive length.</summary>
    public static IReadOnlyDictionary<string, int> CountAll(string text, IEnumerable<string> patterns)
    {
        ArgumentNullException.ThrowIfNull(text);
        ArgumentNullException.ThrowIfNull(patterns);
        var counts = new Dictionary<string, int>();
        var byHash = new Dictionary<ulong, List<string>>();
        var length = 0;
        foreach (var pattern in patterns)
        {
            ArgumentException.ThrowIfNullOrEmpty(pattern);
            length = length == 0 ? pattern.Length : length;
            if (pattern.Length != length)
            {
                throw new ArgumentException("patterns of different lengths", nameof(patterns));
            }
            if (counts.TryAdd(pattern, 0))
            {
                var hash = WindowHashes(pattern, length).Single();
                if (!byHash.TryGetValue(hash, out var same))
                {
                    byHash[hash] = same = [];
                }
                same.Add(pattern);
            }
        }
        if (length == 0)
        {
            return counts;
        }
        var start = 0;
        foreach (var hash in WindowHashes(text, length))
        {
            foreach (var pattern in byHash.GetValueOrDefault(hash) ?? [])
            {
                if (text.AsSpan(start, length).SequenceEqual(pattern)) // hashes can collide
                {
                    counts[pattern]++;
                }
            }
            start++;
        }
        return counts;
    }

    /// <summary>The longest substring that occurs at least twice, the earliest one on ties.</summary>
    public static string LongestRepeated(string s)
    {
        ArgumentNullException.ThrowIfNull(s);
        var best = "";
        var (low, high) = (0, s.Length - 1); // the length of the answer is in [low, high]
        while (low < high)
        {
            var length = (low + high + 1) / 2;
            var start = FirstRepeated(s, length);
            if (start < 0)
            {
                high = length - 1;
            }
            else
            {
                low = length;
                best = s.Substring(start, length);
            }
        }
        return best;
    }

    /// <summary>The earliest start of a substring of this length that occurs again, or -1.</summary>
    private static int FirstRepeated(string s, int length)
    {
        var first = new Dictionary<ulong, int>();
        var (best, start) = (-1, 0);
        foreach (var hash in WindowHashes(s, length))
        {
            // the characters are compared only when the repeat improves the answer
            if (!first.TryAdd(hash, start)
                && first[hash] is var earlier
                && (best < 0 || earlier < best)
                && s.AsSpan(earlier, length).SequenceEqual(s.AsSpan(start, length)))
            {
                best = earlier;
            }
            start++;
        }
        return best;
    }

    /// <summary>The hash of every window of this length, each found in O(1) from the one before.</summary>
    private static IEnumerable<ulong> WindowHashes(string s, int length)
    {
        var high = 1UL; // the weight of the character that leaves the window
        for (var i = 1; i < length; i++)
        {
            high = Multiply(high, Base);
        }
        var hash = 0UL;
        for (var end = 0; end < s.Length; end++)
        {
            if (end >= length)
            {
                hash = (hash + Mod - Multiply(s[end - length], high)) % Mod;
            }
            hash = (Multiply(hash, Base) + s[end]) % Mod;
            if (end >= length - 1)
            {
                yield return hash;
            }
        }
    }

    /// <summary>a · b modulo 2^61 - 1: as 2^61 counts as 1, the bits above 61 are added to the ones below.</summary>
    private static ulong Multiply(ulong a, ulong b)
    {
        var high = Math.BigMul(a, b, out var low);
        return ((low & Mod) + ((low >> 61) | (high << 3))) % Mod;
    }
}
