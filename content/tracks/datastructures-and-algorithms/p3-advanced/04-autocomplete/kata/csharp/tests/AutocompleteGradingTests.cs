using Xunit;

namespace Dojo.Tests;

public class AutocompleteGradingTests
{
    private static string RandomWord(Random random, int length, int alphabet) =>
        string.Concat(Enumerable.Range(0, length).Select(_ => (char)('a' + random.Next(alphabet))));

    /// <summary>The distinct prefixes of all words: the nodes a pruned trie must have.</summary>
    private static int SlowNodeCount(IEnumerable<string> words) =>
        words.SelectMany(word => Enumerable.Range(1, word.Length).Select(end => word[..end])).Distinct().Count();

    [Fact]
    public void Random_operations_match_a_plain_dictionary()
    {
        var random = new Random(51);
        var expected = new Dictionary<string, long>();
        var ac = new Autocomplete();
        for (var step = 0; step < 4_000; step++)
        {
            var word = RandomWord(random, random.Next(1, 6), 3);
            if (random.Next(4) == 0)
            {
                Assert.Equal(expected.Remove(word), ac.Remove(word));
            }
            else
            {
                var times = random.Next(1, 4);
                expected[word] = expected.GetValueOrDefault(word) + times;
                ac.Add(word, times);
            }
            var (prefix, k) = (RandomWord(random, random.Next(4), 3), random.Next(5));
            var matching = expected.Where(entry => entry.Key.StartsWith(prefix, StringComparison.Ordinal)).ToList();
            Assert.Equal(expected.Count, ac.Count);
            Assert.Equal(expected.GetValueOrDefault(word), ac.Frequency(word));
            Assert.Equal(expected.ContainsKey(word), ac.Contains(word));
            Assert.Equal(matching.Count, ac.CountWithPrefix(prefix));
            Assert.Equal(
                matching.OrderByDescending(entry => entry.Value)
                    .ThenBy(entry => entry.Key, StringComparer.Ordinal)
                    .Select(entry => entry.Key)
                    .Take(k),
                ac.Suggest(prefix, k));
            if (step % 50 == 0)
            {
                Assert.Equal(SlowNodeCount(expected.Keys), ac.NodeCount);
            }
        }
    }

    [Fact]
    public void Prefixes_that_are_words_and_words_that_are_prefixes()
    {
        var ac = new Autocomplete();
        ac.Add("car");
        ac.Add("cart");
        ac.Add("carton");
        Assert.Equal(6, ac.NodeCount);
        Assert.True(ac.Remove("cart"));
        Assert.Equal(6, ac.NodeCount); // carton still needs the t
        Assert.True(ac.Contains("carton"));
        Assert.False(ac.Contains("cart"));
        Assert.True(ac.Remove("carton"));
        Assert.Equal(3, ac.NodeCount);
        Assert.False(ac.Remove("carton"));
        Assert.False(ac.Contains("ca"), "a prefix is not a word");
        Assert.Equal(1, ac.CountWithPrefix(""));
        Assert.Equal(0, ac.CountWithPrefix("x"));
        Assert.Empty(ac.Suggest("x", 3));
        Assert.Equal(["car"], ac.Suggest("", 10));
    }

    [Fact]
    public void Ties_are_broken_by_the_characters_not_by_the_culture()
    {
        var ac = new Autocomplete();
        foreach (var word in new[] { "a", "B", "b", "A" })
        {
            ac.Add(word);
        }
        Assert.Equal(["A", "B", "a", "b"], ac.Suggest("", 4));
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        var ac = new Autocomplete();
        Assert.ThrowsAny<ArgumentException>(() => ac.Add(""));
        Assert.ThrowsAny<ArgumentException>(() => ac.Add(null!));
        Assert.ThrowsAny<ArgumentException>(() => ac.Add("a", 0));
        Assert.ThrowsAny<ArgumentException>(() => ac.Remove(""));
        Assert.ThrowsAny<ArgumentException>(() => ac.CountWithPrefix(null!));
        Assert.ThrowsAny<ArgumentException>(() => ac.Suggest("a", -1));
        Assert.Equal(0, ac.Count);
    }

    [Fact]
    public void Many_words_and_many_queries_are_fast()
    {
        var random = new Random(52);
        string[] words = [.. Enumerable.Range(0, 200_000).Select(_ => RandomWord(random, random.Next(1, 13), 26))];
        var ac = new Autocomplete();
        Limit.Within(6, () =>
        {
            foreach (var word in words)
            {
                ac.Add(word, random.Next(1, 9));
            }
            Assert.True(words.All(word => ac.CountWithPrefix(word[..Math.Min(3, word.Length)]) > 0));
            Assert.True(words.Where(word => word.Length >= 6).All(word => ac.Suggest(word[..6], 5).Count > 0));
        });
        Assert.Equal(words.Distinct().Count(), ac.Count);
        long[] top = [.. ac.Suggest("", 3).Select(ac.Frequency)];
        Assert.Equal(3, top.Length);
        Assert.Equal(top.OrderDescending(), top); // most frequent first
    }
}
