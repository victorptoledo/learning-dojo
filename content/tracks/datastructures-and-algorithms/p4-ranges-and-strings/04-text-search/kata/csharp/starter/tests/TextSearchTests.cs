using Xunit;

namespace Dojo.Tests;

public class TextSearchTests
{
    [Fact]
    public void Prefix_function_and_overlapping_matches()
    {
        Assert.Equal([0, 0, 1, 2, 3, 0, 1], TextSearch.PrefixFunction("ababaca"));
        Assert.Equal([0, 1, 2], TextSearch.FindAll("aaaa", "aa"));
        Assert.Equal([2, 4], TextSearch.FindAll("xyababab", "abab"));
    }

    [Theory]
    [InlineData("abcabcabc", 3)]
    [InlineData("abcab", 5)]
    [InlineData("zzzz", 1)]
    public void Periods(string s, int expected) => Assert.Equal(expected, TextSearch.SmallestPeriod(s));

    [Fact]
    public void Many_patterns_and_repeats()
    {
        var expected = new Dictionary<string, int> { ["ana"] = 2, ["nan"] = 1, ["xyz"] = 0 };
        Assert.Equal(expected, TextSearch.CountAll("banana", ["ana", "nan", "xyz"]));
        Assert.Equal("ana", TextSearch.LongestRepeated("banana"));
        Assert.Equal("", TextSearch.LongestRepeated("abc"));
    }
}
