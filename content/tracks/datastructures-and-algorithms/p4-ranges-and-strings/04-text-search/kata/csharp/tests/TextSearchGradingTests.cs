using Xunit;

namespace Dojo.Tests;

public class TextSearchGradingTests
{
    private const double Seconds = 6;

    private static string Letters(Random random, int length, int alphabet) =>
        string.Create(length, 0, (letters, _) =>
        {
            for (var i = 0; i < letters.Length; i++)
            {
                letters[i] = (char)('a' + random.Next(alphabet));
            }
        });

    // ---- slow references ----

    private static IEnumerable<int> SlowPrefixFunction(string p) =>
        Enumerable.Range(1, p.Length).Select(end =>
            Enumerable.Range(0, end).Last(k => p[..k] == p[(end - k)..end]));

    private static IEnumerable<int> SlowFind(string text, string pattern) =>
        Enumerable.Range(0, Math.Max(0, text.Length - pattern.Length + 1))
            .Where(i => text.Substring(i, pattern.Length) == pattern);

    private static int SlowPeriod(string s) =>
        Enumerable.Range(1, s.Length)
            .FirstOrDefault(p => string.Concat(Enumerable.Repeat(s[..p], s.Length / p)) == s);

    private static string SlowRepeated(string s)
    {
        for (var length = s.Length - 1; length > 0; length--)
        {
            for (var i = 0; i + length <= s.Length; i++)
            {
                if (s.IndexOf(s.Substring(i, length), i + 1, StringComparison.Ordinal) >= 0)
                {
                    return s.Substring(i, length);
                }
            }
        }
        return "";
    }

    [Fact]
    public void Every_function_matches_a_slow_reference()
    {
        var random = new Random(1);
        for (var round = 0; round < 600; round++)
        {
            var alphabet = random.Next(1, 4);
            var text = Letters(random, random.Next(30), alphabet);
            var pattern = Letters(random, random.Next(1, 6), alphabet);
            Assert.Equal(SlowPrefixFunction(pattern), TextSearch.PrefixFunction(pattern));
            Assert.Equal(SlowFind(text, pattern), TextSearch.FindAll(text, pattern));
            Assert.Equal((text, SlowPeriod(text)), (text, TextSearch.SmallestPeriod(text)));
            Assert.Equal((text, SlowRepeated(text)), (text, TextSearch.LongestRepeated(text)));
            var length = random.Next(1, 5);
            string[] patterns = [.. Enumerable.Range(0, random.Next(1, 6)).Select(_ => Letters(random, length, alphabet))];
            var expected = patterns.Distinct().ToDictionary(p => p, p => SlowFind(text, p).Count());
            Assert.Equal(expected, TextSearch.CountAll(text, patterns));
        }
    }

    [Theory]
    [InlineData("", 0)]
    [InlineData("q", 1)]
    [InlineData("abaab", 5)] // its border does not divide the length
    [InlineData("abaabaaba", 3)]
    public void Periods_and_edges(string s, int expected) => Assert.Equal(expected, TextSearch.SmallestPeriod(s));

    [Theory]
    [InlineData("", "")]
    [InlineData("x", "")]
    [InlineData("aaaa", "aaa")] // occurrences may overlap
    [InlineData("abxyab", "ab")]
    [InlineData("abcdcdab", "ab")] // among the longest, the one that occurs first
    [InlineData("😀x😀", "😀")]
    public void Repeats_and_edges(string s, string expected) => Assert.Equal(expected, TextSearch.LongestRepeated(s));

    [Fact]
    public void Searches_and_edges()
    {
        Assert.Empty(TextSearch.PrefixFunction(""));
        Assert.Empty(TextSearch.FindAll("", "a"));
        Assert.Empty(TextSearch.FindAll("ab", "abc"));
        Assert.Equal([1, 4], TextSearch.FindAll("é😀é😀", "😀")); // positions count chars
        Assert.Empty(TextSearch.FindAll("e\u0301", "é")); // characters, not the rules of a culture
        Assert.Empty(TextSearch.CountAll("abc", []));
        Assert.Equal(new Dictionary<string, int> { ["abcd"] = 0 }, TextSearch.CountAll("abc", ["abcd"]));
        Assert.Equal(new Dictionary<string, int> { ["aa"] = 3 }, TextSearch.CountAll("aaaa", ["aa", "aa"]));
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.FindAll("abc", ""));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.FindAll("abc", null!));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.FindAll(null!, "a"));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.PrefixFunction(null!));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.SmallestPeriod(null!));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.LongestRepeated(null!));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.CountAll("abc", ["ab", "abc"]));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.CountAll("abc", [""]));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.CountAll("abc", ["a", null!]));
        Assert.ThrowsAny<ArgumentException>(() => TextSearch.CountAll(null!, ["a"]));
    }

    // ---- scale ----

    [Fact]
    public void Repetitive_text_and_pattern()
    {
        var text = new string('a', 4_000_000);
        var pattern = new string('a', 1_000_000);
        Limit.Within(Seconds, () =>
        {
            var starts = TextSearch.FindAll(text, pattern);
            Assert.Equal(3_000_001, starts.Count);
            Assert.Equal(2_999_999, starts[2_999_999]);
            Assert.Empty(TextSearch.FindAll(text, pattern + "b"));
        });
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(1, TextSearch.SmallestPeriod(text));
            Assert.Equal(4_000_001, TextSearch.SmallestPeriod(text + "b"));
        });
    }

    [Fact]
    public void Many_patterns_of_one_length()
    {
        var random = new Random(2);
        var text = Letters(random, 1_000_000, 2);
        string[] present =
            [.. Enumerable.Range(0, 20_000).Select(_ => text.Substring(random.Next(text.Length - 300), 300))];
        string[] absent = [.. Enumerable.Range(0, 20_000).Select(_ => Letters(random, 300, 2))];
        Limit.Within(Seconds, () =>
        {
            var counts = TextSearch.CountAll(text, [.. present, .. absent]);
            Assert.True(present.All(p => counts[p] == 1), "every pattern cut from the text occurs once");
            Assert.True(absent.All(p => counts[p] == 0), "the random patterns do not occur");
        });
    }

    [Fact]
    public void Very_long_patterns()
    {
        var random = new Random(4);
        var text = Letters(random, 1_000_000, 2);
        string[] patterns = [.. Enumerable.Range(0, 40).Select(_ => text.Substring(random.Next(940_000), 60_000))];
        Limit.Within(Seconds, () =>
        {
            var counts = TextSearch.CountAll(text, patterns);
            Assert.True(patterns.All(p => counts[p] == 1));
        });
    }

    [Fact]
    public void Longest_repeat_in_a_long_text()
    {
        var random = new Random(3);
        var planted = Letters(random, 500, 13);
        var (a, b, c) = (Letters(random, 100_000, 13), Letters(random, 150_000, 13), Letters(random, 50_000, 13));
        var twice = Letters(random, 150_000, 4);
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(planted, TextSearch.LongestRepeated($"{a}<{planted}>{b}[{planted}]{c}"));
            Assert.True(TextSearch.LongestRepeated(twice + twice) == twice);
        });
    }
}
